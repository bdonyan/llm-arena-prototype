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

    def test_panel_and_smoke_are_distinct_declared_units(self):
        panel = p.cases(self.cfg, "pilot")
        self.assertEqual(len(panel), 12)
        self.assertEqual(len({c["id"] for c in panel}), 12)
        self.assertEqual(len(p.cases(self.cfg, "smoke")), 1)
        for buyer in self.cfg["models"]:
            self.assertEqual(sum(c["buyer"] == buyer for c in panel), 4)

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
