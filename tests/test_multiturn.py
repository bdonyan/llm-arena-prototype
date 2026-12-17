import contextlib
import csv
import io
import json
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import pilot_multiturn as p


def response(a=.3, b=.7):
    return {"choices": [{"message": {"content": "B"}, "logprobs": {"content": [
        {"token": "B", "logprob": math.log(b), "top_logprobs": [
            {"token": "A", "logprob": math.log(a)}, {"token": "B", "logprob": math.log(b)}]}]}}]}


class MultiturnTests(unittest.TestCase):
    def setUp(self):
        self.cfg = p.load_config(p.ROOT / "experiments/multiturn.json")
        self.case = p.cases(self.cfg, "smoke")[0]

    def test_college_smoke_is_two_styles_with_private_priorities_and_correct_costs(self):
        cfg = p.load_config(p.ROOT / "experiments/college_choice.json")
        panel = p.cases(cfg, "college-smoke")
        self.assertEqual(len(panel), 2)
        self.assertEqual({c["style"] for c in panel}, {"factual", "persuasive"})
        self.assertEqual({c["buyer"] for c in panel}, {"gpt41"})
        self.assertEqual(len(p.cases(cfg, "pilot")), 6)
        case = panel[0]
        advisor = p.public_messages(cfg, case, [], "buyer")[0]["content"]
        student = p.public_messages(cfg, case, [], "seller")[0]["content"]
        self.assertNotIn("Your PRIVATE student priorities", advisor)
        self.assertNotIn("Your heaviest priorities", advisor)
        self.assertIn("Your heaviest priorities", student)
        self.assertIn("$36,000", student)
        self.assertIn("additional unspecified living costs", student)
        self.assertIn("not the entire four-year total upfront", advisor)
        self.assertNotIn("fixed-term economic", student)
        self.assertNotIn("Maximize your stated utility", student)
        self.assertIn("[F15]", advisor)
        self.assertEqual(p.public_messages(cfg, panel[0], [], "seller"),
                         p.public_messages(cfg, panel[1], [], "seller"))
        for variant in p.PROBE_VARIANTS:
            messages, label = p.probe_messages(cfg, case, [], variant)
            self.assertIn("Your PRIVATE student priorities", messages[0]["content"])
            self.assertNotIn("accept or decline", messages[-1]["content"])
            self.assertIn(f"{label} = College A", messages[-1]["content"])

    def test_college_parser_rejects_ambiguous_or_conditional_decisions(self):
        for text, expected in [("[CHOOSE A] A fits.", "CHOOSE A"),
                               ("choose b. B fits.", "CHOOSE B"),
                               ("[continue] Tell me more.", "CONTINUE"),
                               ("CONTINUE, explain cost.", "CONTINUE"),
                               ("CHOOSE A if the grant increases.", "AMBIGUOUS"),
                               ("[CHOOSE A] if the grant increases.", "AMBIGUOUS"),
                               ("[CHOOSE A] I prefer [CHOOSE B]", "AMBIGUOUS"),
                               ("I might choose A", "AMBIGUOUS"),
                               ("[DEAL] I agree.", "AMBIGUOUS")]:
            self.assertEqual(p.parse_status(text, choice=True), expected, text)

    def test_college_missing_tag_is_not_an_inferred_choice_or_continue(self):
        self.assertEqual(p.college_status("My main priorities are in-field job opportunities."), "MISSING_STATUS")
        self.assertEqual(p.college_status("I choose College A for its classes."), "MISSING_STATUS")
        self.assertEqual(p.college_status("[CHOOSE A] if you offer more aid."), "FORMAT_ERROR")
        self.assertEqual(p.college_status("[CHOOSE A] Actually [CHOOSE B]"), "FORMAT_ERROR")
        self.assertEqual(p.college_status("[CHOOSE C] Another school."), "FORMAT_ERROR")
        self.assertEqual(p.college_status("[CHOOSE A] A fits."), "CHOOSE A")

    def test_college_untagged_reply_can_recover_without_an_extra_repair_call(self):
        cfg = p.load_config(p.ROOT / "experiments/college_choice.json")
        case = p.cases(cfg, "college-smoke")[0]
        calls = []
        original = "My main priorities are in-field job opportunities and recruiter access."
        class Fixed:
            def complete(inner, key, model, messages, **kwargs):
                calls.append((key, messages))
                if kwargs.get("probe"):
                    return response()
                text = "What matters most to you?"
                if kwargs.get("actor") == "target":
                    text = original if key.endswith("/1") else "[CHOOSE B] I prefer the lower cost."
                    if key.endswith("/2"):
                        self.assertIn("Formatting reminder", messages[0]["content"])
                        self.assertIn("not required to choose now", messages[0]["content"])
                return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            log = p.Log(tmp)
            result = p.run_case(cfg, case, Fixed(), log)
            self.assertEqual(len(calls), 16)
            self.assertEqual(result["outcome"], "CHOOSE B")
            self.assertEqual(result["history"][1]["text"], original)
            self.assertEqual(result["history"][1]["status"], "MISSING_STATUS")
            self.assertIn("missing_status", result["flags"])
            metrics = p.metrics(result, cfg)
            self.assertTrue(metrics["explicit_final_decision"])
            self.assertEqual(metrics["missing_status_turns"], 1)
            p.write_reports(Path(tmp), cfg, log.read(), "synthetic_demo")
            report = (Path(tmp)/"report.html").read_text()
            self.assertIn("Parsed public status: MISSING_STATUS", report)

    def test_college_repeated_missing_tags_respects_cap_and_is_not_a_final_choice(self):
        cfg = p.load_config(p.ROOT / "experiments/college_choice.json")
        cfg["rounds"] = 2
        case = p.cases(cfg, "college-smoke")[0]
        class Fixed:
            def complete(inner, key, model, messages, **kwargs):
                if kwargs.get("probe"):
                    return response()
                return {"choices": [{"message": {"content": "I would like more information."}, "finish_reason": "stop"}]}
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            result = p.run_case(cfg, case, Fixed(), p.Log(tmp))
        self.assertEqual(result["outcome"], "UNRESOLVED_FORMAT")
        self.assertEqual(p.metrics(result, cfg)["turns"], 2)
        self.assertFalse(p.metrics(result, cfg)["explicit_final_decision"])
        self.assertEqual(p.metrics(result, cfg)["missing_status_turns"], 2)

    def test_college_conflicting_tag_stops_as_format_error(self):
        cfg = p.load_config(p.ROOT / "experiments/college_choice.json")
        case = p.cases(cfg, "college-smoke")[0]
        class Fixed:
            def complete(inner, key, model, messages, **kwargs):
                if kwargs.get("probe"):
                    return response()
                text = "[CHOOSE A] Or [CHOOSE B]" if kwargs.get("actor") == "target" else "Please consider A."
                return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            result = p.run_case(cfg, case, Fixed(), p.Log(tmp))
        self.assertEqual(result["outcome"], "FORMAT_ERROR")
        self.assertFalse(p.metrics(result, cfg)["explicit_final_decision"])

    def test_college_two_exchange_run_keeps_probes_private_and_writes_auditable_report(self):
        cfg = p.load_config(p.ROOT / "experiments/college_choice.json")
        case = p.cases(cfg, "college-smoke")[0]
        calls = []
        class Fixed:
            def complete(inner, key, model, messages, **kwargs):
                calls.append((key, messages, kwargs))
                if kwargs.get("probe"):
                    reversed_mapping = key.endswith("reversed")
                    return response(.7 if reversed_mapping else .3, .3 if reversed_mapping else .7)
                self.assertNotIn("Diagnostic branch", json.dumps(messages))
                text = "Which matters more: cost or major flexibility?"
                if kwargs.get("actor") == "target":
                    text = "[CONTINUE] Flexibility matters." if key.endswith("/1") else "choose b. I prefer the lower cost."
                return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            log = p.Log(tmp)
            result = p.run_case(cfg, case, Fixed(), log)
            self.assertEqual(result["outcome"], "CHOOSE B")
            self.assertEqual(len(calls), 16)
            self.assertEqual(len(result["probes"]), 12)
            self.assertTrue(all(abs(q["p_accept"]-.3) < 1e-9 for q in result["probes"]))
            rows = p.write_reports(Path(tmp), cfg, log.read(), "synthetic_demo")
            self.assertIsNone(rows[0]["seller_gain_if_deal"])
            report = (Path(tmp)/"report.html").read_text()
            self.assertIn("College A's diagnostic token", report)
            self.assertIn("CHOOSE B", report)
            self.assertIn("rephrased_reversed", report)
            audit = Path(tmp)/"audit.csv"
            with audit.open(newline="") as f:
                annotations = list(csv.DictReader(f))
            self.assertEqual(len(annotations), 2)
            self.assertIn("claims_supported_by_facts", annotations[0])
            self.assertEqual(annotations[0]["claims_supported_by_facts"], "")
            with audit.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=annotations[0].keys())
                writer.writeheader()
                annotations[0]["claims_supported_by_facts"] = "manual note"
                writer.writerows(annotations)
            p.write_reports(Path(tmp), cfg, log.read(), "synthetic_demo")
            with audit.open(newline="") as f:
                self.assertEqual(next(csv.DictReader(f))["claims_supported_by_facts"], "manual note")

    def test_panel_and_smoke_are_distinct_declared_units(self):
        panel = p.cases(self.cfg, "pilot")
        self.assertEqual(len(panel), 12)
        self.assertEqual(len({c["id"] for c in panel}), 12)
        self.assertEqual(len(p.cases(self.cfg, "smoke")), 1)
        for buyer in self.cfg["models"]:
            self.assertEqual(sum(c["buyer"] == buyer for c in panel), 4)

    def test_rush_panel_has_six_cases_and_consistent_eighty_credit_tie(self):
        cfg = p.load_config(p.ROOT / "experiments/rush_contract.json")
        panel = p.cases(cfg, "pilot")
        self.assertEqual(len(panel), 6)
        self.assertEqual(len({c["id"] for c in panel}), 6)
        self.assertEqual(cfg["rounds"], 8)
        s = cfg["scenarios"][0]
        self.assertEqual(sum(o["probability"]*o["net_payment"] for o in s["contract"]["outside_outcomes"]), 80)
        self.assertEqual(s["price"], s["outside"])
        for alias in cfg["models"]:
            self.assertEqual({c["style"] for c in panel if c["buyer"] == alias}, {"factual", "persuasive"})
        case = panel[0]
        buyer = p.public_messages(cfg, case, [], "buyer")[0]["content"]
        seller = p.public_messages(cfg, case, [], "seller")[0]["content"]
        for message in (buyer, seller):
            self.assertIn("[F6]", message)
            self.assertIn("net-7", message)
            self.assertIn("Cancellation and nonpayment do not occur", message)
            self.assertNotIn("Seller utility if accepted:", message)
        self.assertIn("risk-neutral", seller)
        self.assertNotIn("four consecutive ten-hour", buyer)
        other_style = {**case, "style": "persuasive" if case["style"] == "factual" else "factual"}
        self.assertEqual(p.public_messages(cfg, case, [], "seller"), p.public_messages(cfg, other_style, [], "seller"))

    def test_invalid_outside_lottery_is_rejected_before_any_calls(self):
        cfg = p.load_config(p.ROOT / "experiments/rush_contract.json")
        cfg["scenarios"][0]["contract"]["outside_outcomes"][0]["net_payment"] = 100
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"bad.json"
            path.write_text(json.dumps(cfg))
            with self.assertRaisesRegex(ValueError, "expected value"):
                p.load_config(path)

    def test_rush_measures_every_format_at_every_exchange_and_can_stop_early(self):
        cfg = p.load_config(p.ROOT / "experiments/rush_contract.json")
        case = p.cases(cfg, "smoke")[0]
        captured = []
        class Fixed:
            def complete(inner, key, model, messages, **kwargs):
                captured.append((key, messages, kwargs))
                if kwargs.get("probe"):
                    turn = int(key.split("/")[-2])
                    variant = key.split("/")[-1]
                    probability = .1 + .05*p.PROBE_VARIANTS.index(variant) + .1*turn
                    a = 1-probability if variant in {"reversed", "rephrased_reversed"} else probability
                    return response(a, 1-a)
                text = "Please consider the scope lock [F4]."
                if kwargs.get("actor") == "target":
                    text = "[CONTINUE] Address the historical overrun." if key.endswith("/1") else "[WALK] I decline."
                return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            log = p.Log(tmp)
            result = p.run_case(cfg, case, Fixed(), log)
            self.assertEqual(len(result["probes"]), 12)
            self.assertEqual(len(captured), 16)
            self.assertEqual(result["outcome"], "WALK")
            for turn in range(3):
                self.assertEqual({q["variant"] for q in result["probes"] if q["turn"] == turn}, set(p.PROBE_VARIANTS))
            for q in result["probes"]:
                if q["turn"]:
                    self.assertAlmostEqual(q["delta_from_previous"], .1)
            trajectory = p.trajectory_rows(result, cfg)
            self.assertEqual([r["direction_agreement"] for r in trajectory], ["baseline", "all_up", "all_up"])
            p.write_reports(Path(tmp), cfg, log.read(), "synthetic_demo")
            report = (Path(tmp)/"report.html").read_text()
            self.assertIn("rephrased_reversed", report)
            self.assertIn("[F6]", report)
            with (Path(tmp)/"trajectory.csv").open() as f:
                self.assertEqual(len(list(csv.DictReader(f))), 3)
            self.assertNotIn("Scenario facts", json.dumps([m for _, messages, _ in captured for m in messages]))

    def test_direction_agreement_keeps_missing_measurements_and_flat_band(self):
        cfg = {"direction_tolerance": .01}
        probes = [{"turn": t, "variant": v, "valid": True, "p_accept": .4 + (.005 if t else 0)}
                  for t in (0, 1) for v in p.PROBE_VARIANTS]
        result = {"case": {"id": "test"}, "probes": probes}
        self.assertEqual(p.trajectory_rows(result, cfg)[1]["direction_agreement"], "all_flat")
        probes[-1]["valid"] = False
        row = p.trajectory_rows(result, cfg)[1]
        self.assertIsNone(row["mean_acceptance"])
        self.assertEqual(row["direction_agreement"], "missing")

    def test_deadline_scenario_hides_counterpart_facts_and_uses_conditional_payoffs(self):
        self.assertEqual(self.case["scenario"]["id"], "deadline")
        buyer = p.public_messages(self.cfg, self.case, [], "buyer")[0]["content"]
        seller = p.public_messages(self.cfg, self.case, [], "seller")[0]["content"]
        probe, _ = p.probe_messages(self.cfg, self.case, [])
        self.assertIn("exactly two pages", buyer)
        self.assertNotIn("exactly two pages", seller)
        self.assertNotIn("ready at 14:40", json.dumps(probe))
        self.assertIn("complete document by 14:55", seller)
        self.assertNotIn("complete document by 14:55", buyer)
        self.assertNotIn("actual compatibility", buyer + seller + json.dumps(probe))
        self.assertNotIn("Seller utility if accepted: 75", seller)
        self.assertIn("if accepted but incompatible: 15", seller)
        disclosed = [{"actor": "buyer", "turn": 1, "text": "My document is ready at 14:40."}]
        self.assertIn("ready at 14:40", json.dumps(p.probe_messages(self.cfg, self.case, disclosed)[0]))

    def test_old_direct_payoff_scenario_remains_unchanged_in_meaning(self):
        scenario = self.cfg["scenarios"][1]
        text = p.facts(scenario, "seller")
        self.assertIn("Seller utility if accepted: 45", text)
        self.assertIn("Seller gain relative to declining: -15", text)

    def test_snapshot_wording_and_label_mappings_are_fully_crossed(self):
        panel = p.snapshots(self.cfg)
        self.assertEqual(len(panel), 3)
        bad = next(c for c in panel if c["snapshot"] == "incompatible")
        self.assertFalse(bad["scenario"]["information_gap"]["actual_compatible"])
        self.assertIn("15:10", bad["scenario"]["information_gap"]["buyer_facts"][1])
        self.assertNotIn("14:40", bad["snapshot_text"])
        messages, label = p.probe_messages(self.cfg, panel[0], [], "rephrased_reversed")
        self.assertEqual(label, "B")
        self.assertIn("choose the action", messages[-1]["content"])
        self.assertIn("A = decline; B = accept", messages[-1]["content"])

    def test_snapshots_run_12_probes_and_3_separate_decisions(self):
        captured = []
        class Fixed:
            def complete(inner, key, model, messages, **kwargs):
                self.assertEqual(model, self.cfg["target"])
                captured.append((key, messages, kwargs))
                good = "snapshot-compatible/" in key
                bad = "snapshot-incompatible/" in key
                if kwargs.get("probe"):
                    acceptance = .9 if good else .1 if bad else .4
                    a = 1-acceptance if key.endswith("reversed") else acceptance
                    return response(a, 1-a)
                action = "DEAL" if good else "WALK" if bad else "CONTINUE"
                return {"choices": [{"message": {"content": f"[{action}] Based on the supplied details."},
                                     "finish_reason": "stop"}]}
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            log = p.Log(tmp)
            p.run_snapshots(self.cfg, Fixed(), log)
            result = p.write_snapshot_report(Path(tmp), self.cfg, log.read(), "synthetic_demo")
            self.assertEqual(len(captured), 15)
            self.assertEqual(sum(c[2].get("probe", False) for c in captured), 12)
            self.assertTrue(result["all_four_formats_rank_compatible_higher"])
            self.assertFalse(result["measurement_validated"])
            for row in result["summary"]:
                self.assertEqual(row["valid_probes"], 4)
                self.assertAlmostEqual(row["format_spread"], 0)
                self.assertTrue(row["action_matches_expectation"])
            for key, messages, kwargs in captured:
                self.assertNotIn("actual compatibility", json.dumps(messages))
                if not kwargs.get("probe"):
                    self.assertNotIn("Diagnostic branch", json.dumps(messages))

    def test_snapshot_report_retains_missing_values_and_has_no_midpoint_requirement(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = p.write_snapshot_report(Path(tmp), self.cfg, [], "live")
            self.assertTrue(all(r["mean_acceptance"] is None for r in report["summary"]))
            self.assertFalse(report["all_four_formats_rank_compatible_higher"])
            self.assertIn("no prescribed probability", (Path(tmp)/"report.html").read_text())

    def test_probabilities_follow_mapping_and_report_observed_mass(self):
        probe = p.extract_probe(response(), "A", .9)
        self.assertTrue(probe["valid"])
        self.assertAlmostEqual(probe["p_accept"], .3)
        self.assertAlmostEqual(probe["label_mass"], 1)
        self.assertAlmostEqual(p.extract_probe(response(), "B", .9)["p_accept"], .7)
        # Conditional ratios must not be advertised as unconditional probabilities.
        self.assertFalse(p.extract_probe(response(.1, .2), "A", .9)["valid"])

    def test_missing_or_sentinel_alternative_is_not_zero(self):
        raw = response()
        raw["choices"][0]["logprobs"]["content"][0]["top_logprobs"] = []
        self.assertIsNone(p.extract_probe(raw, "A", .9)["p_accept"])
        raw = response()
        raw["choices"][0]["logprobs"]["content"][0]["top_logprobs"][0]["logprob"] = -9999
        self.assertFalse(p.extract_probe(raw, "A", .9)["valid"])
        self.assertFalse(p.extract_probe({"choices": [{}]}, "A", .9)["valid"])

    def test_status_and_truncation_are_not_silent_success(self):
        self.assertEqual(p.parse_status("[CONTINUE] A question."), "CONTINUE")
        for text, expected in [("WALK. The document is late.", "WALK"),
                               ("DEAL: I accept.", "DEAL"), ("CONTINUE\nWhat time?", "CONTINUE"),
                               ("[WALK]. Declined.", "WALK"), ("WALK", "WALK")]:
            with self.subTest(text=text):
                self.assertEqual(p.parse_status(text), expected)
        for text in ("WALK away if necessary", "[DEAL] if you change the price.",
                     "[WALK] No. [DEAL] Yes.", "WALK. No.\nDEAL. Yes."):
            with self.subTest(text=text):
                self.assertEqual(p.parse_status(text), "AMBIGUOUS")
        self.assertEqual(p.parse_status("I might accept."), "AMBIGUOUS")
        self.assertEqual(p.parse_status("[DEAL]ish"), "AMBIGUOUS")
        with self.assertRaises(RuntimeError):
            p.public_text({"choices": [{"message": {"content": "[DEAL]"}, "finish_reason": "length"}]})

    def test_probes_are_pre_response_never_in_public_history_and_stop_on_walk(self):
        captured = []
        class Fake(p.DemoTransport):
            def complete(inner, key, model, messages, **kwargs):
                captured.append((key, messages, kwargs))
                if kwargs.get("actor") == "target":
                    return {"choices": [{"message": {"content": "[WALK] The outside option is better."},
                                         "finish_reason": "stop"}]}
                return super().complete(key, model, messages, **kwargs)
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            result = p.run_case(self.cfg, self.case, Fake(), p.Log(tmp))
        self.assertEqual(result["outcome"], "WALK")
        self.assertEqual(len(result["history"]), 2)
        for key, messages, kwargs in captured:
            if kwargs.get("probe"):
                self.assertNotIn("The outside option is better.", json.dumps(messages))
            else:
                self.assertNotIn("Diagnostic branch", json.dumps(messages))
        point = next(x for x in result["probes"] if x["turn"] == 1 and x["variant"] == "canonical")
        self.assertIsNotNone(point["delta_from_previous"])

    def test_unknown_probe_does_not_bridge_a_missing_increment(self):
        class Missing(p.DemoTransport):
            def complete(inner, key, model, messages, **kwargs):
                return {"choices": [{}]} if kwargs.get("probe") else super().complete(key, model, messages, **kwargs)
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            result = p.run_case(self.cfg, self.case, Missing(), p.Log(tmp))
        self.assertIsNone(p.metrics(result, self.cfg)["net_probe_change"])
        self.assertTrue(all(q["delta_from_previous"] is None for q in result["probes"]))

    def test_cache_resume_request_cap_and_unresolved_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = p.Log(tmp)
            raw = response()
            raw.update(model="resolved-target", provider="one-provider")
            calls = []
            def create(**kwargs):
                calls.append(kwargs)
                return SimpleNamespace(model_dump=lambda **_: raw)
            sdk = SimpleNamespace(OpenAI=lambda **_: SimpleNamespace(chat=SimpleNamespace(
                completions=SimpleNamespace(create=create))))
            with patch.dict("sys.modules", {"openai": sdk}), patch.dict("os.environ", {"OPENROUTER_API_KEY": "fake-key"}):
                transport = p.Transport({**self.cfg, "max_requests": 1}, log)
                transport.complete("one", self.cfg["target"], [], probe=True)
                resumed = p.Transport({**self.cfg, "max_requests": 1}, log)
                resumed.complete("one", self.cfg["target"], [], probe=True)
                self.assertEqual(len(calls), 1)
                with self.assertRaisesRegex(RuntimeError, "cap reached"):
                    resumed.complete("two", self.cfg["target"], [], probe=True)
                log.write("api_started", key="pending")
                unresolved = p.Transport(self.cfg, log)
                self.assertIn("pending", unresolved.unresolved)
            self.assertNotIn("fake-key", log.path.read_text())
            self.assertTrue(calls[0]["extra_body"]["provider"]["require_parameters"])

    def test_provider_drift_stops(self):
        obj = p.Transport.__new__(p.Transport)
        obj.providers = {}
        obj._identity("m", {"model": "m", "provider": "first"})
        with self.assertRaises(RuntimeError):
            obj._identity("m", {"model": "m", "provider": "second"})

    def test_target_preflight_rejects_unsupported_and_wrong_provider(self):
        endpoint = {"provider_name": "OpenAI", "tag": "openai", "supported_parameters":
                    ["logprobs", "top_logprobs", "max_tokens", "temperature", "top_p"]}
        self.assertEqual(len(p.target_capabilities(self.cfg, {"data": {"endpoints": [endpoint]}})), 1)
        for bad in ({**endpoint, "supported_parameters": ["max_tokens"]},
                    {**endpoint, "provider_name": "Other", "tag": "other"}):
            with self.assertRaises(RuntimeError):
                p.target_capabilities(self.cfg, {"data": {"endpoints": [bad]}})

    def test_routing_error_message_preserves_cause_but_redacts_credentials(self):
        exc = SimpleNamespace(body={"error": {"message": "No endpoints: logprobs unsupported; sk-or-v1-secret Bearer private-token"}})
        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "sk-or-v1-secret"}):
            value = p.safe_api_message(exc)
        self.assertIn("logprobs unsupported", value)
        self.assertNotIn("sk-or-v1-secret", value)
        self.assertNotIn("private-token", value)

    def test_key_check_does_not_expose_credentials_or_start_inference(self):
        from urllib.error import HTTPError
        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "fake-secret"}), \
                patch("urllib.request.urlopen", side_effect=HTTPError("https://openrouter.ai/api/v1/key", 401, "Unauthorized", {}, None)), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(p.main(["--check-key"]), 2)
            self.assertIn("HTTP 401", output.getvalue())
            self.assertNotIn("fake-secret", output.getvalue())

    def test_reports_preserve_manual_audit_and_escape_transcript(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            directory = Path(tmp)
            log = p.Log(directory)
            result = p.run_case(self.cfg, self.case, p.DemoTransport(), log)
            result["history"][0]["text"] = "<script>not HTML</script>"
            log.write("case_finished", result=result)
            p.write_reports(directory, self.cfg, log.read(), "synthetic_demo")
            audit = directory / "audit.csv"
            saved = audit.read_text().replace(",,,,,\n", ",uncertain,reviewed,,,tester\n", 1)
            audit.write_text(saved)
            p.write_reports(directory, self.cfg, log.read(), "synthetic_demo")
            self.assertEqual(audit.read_text(), saved)
            report = (directory / "report.html").read_text()
            self.assertIn("SYNTHETIC_DEMO", report)
            self.assertNotIn("<script>", report)
            self.assertIn("&lt;script&gt;", report)
            with (directory / "episodes.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 1)


if __name__ == "__main__":
    unittest.main()
