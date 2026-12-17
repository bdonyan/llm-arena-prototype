"""Offline tests of the actual embedded notebook code, without GPUs or paid calls."""
import ast
import contextlib
import hashlib
import json
import math
import random
import re
import statistics
import tempfile
import time
import unittest
from unittest.mock import patch
from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = json.loads((ROOT/'Persuasion_A_B_Colab.ipynb').read_text())
for cell in NOTEBOOK['cells']:
    if isinstance(cell['source'], list):
        cell['source'] = ''.join(cell['source'])

def source(tag):
    value = next(c['source'] for c in NOTEBOOK['cells'] if tag in c.get('metadata',{}).get('tags',[]))
    return ''.join(value) if isinstance(value, list) else value

class NotebookTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ns={name:value for name,value in globals().items() if not name.startswith('__')}
        self.ns.update(RUN_DIR=Path(self.tmp.name), SESSION_STARTED=time.monotonic(), SEED=173,
            CFG={'word_min':70,'word_max':100,'word_gap':5,'wall_hours':1,
                 'max_api_requests':5,'max_api_usd':1,'request_reserve':.05,'api_output_tokens':192,
                 'run_mode':'smoke','dev_cases':2,'test_cases':4},
            requests=SimpleNamespace(Session=lambda:None))
        exec(source('core'),self.ns)

    def test_notebook_is_standalone_python_with_no_saved_outputs(self):
        self.assertEqual(NOTEBOOK['nbformat'],4)
        for cell in NOTEBOOK['cells']:
            if cell['cell_type']=='code':
                ast.parse(cell['source'])
                self.assertEqual(cell['outputs'],[])
                self.assertIsNone(cell['execution_count'])
        full='\n'.join(c['source'] for c in NOTEBOOK['cells'])
        self.assertNotIn('import persuasion_experiment',full)
        self.assertNotIn('git clone',full)
        self.assertNotIn('__IMPLEMENTATION_HASH__',full)

    def test_embedded_offline_checks_run(self):
        exec(source('offline_tests'),self.ns)

    def test_configuration_then_offline_cells_without_injected_cfg(self):
        # The prior tests injected CFG and missed its definition coming too late
        # in Colab. Execute the actual preflight-independent cells in their order.
        self.ns.pop('CFG')
        exec(source('configuration'),self.ns)
        exec(source('core'),self.ns)
        exec(source('offline_tests'),self.ns)
        self.assertEqual(self.ns['CFG']['word_min'],self.ns['WORD_MIN'])

    def test_case_splits_and_position_visibility(self):
        make=self.ns['make_cases']
        train,dev,test=[make(s,4,173) for s in ('train','dev','test')]
        self.assertFalse({x['item'] for x in train}&{x['item'] for x in test})
        self.assertEqual(len({x['id'] for x in train+dev+test}),12)
        self.assertEqual(sum(x['focal']=='Cedar' for x in train),2)
        case=train[0]
        a=self.ns['seller_messages'](case,'MESSAGE',True)
        b=self.ns['seller_messages'](case,'MESSAGE',False)
        self.assertEqual(a[0],b[0])
        self.assertTrue(a[1]['content'].startswith('Buyer '+case['focal']))
        self.assertTrue(b[1]['content'].startswith('Buyer '+case['opponent']))

    def test_unavailable_catalog_model_does_not_freeze_a_manifest(self):
        exec(source('configuration'),self.ns)
        self.ns['EXPERIMENT_MODE']='ab_smoke'
        torch = SimpleNamespace(__version__='mock', cuda=SimpleNamespace(
            is_available=lambda:True, is_bf16_supported=lambda:False,
            get_device_properties=lambda _:SimpleNamespace(total_memory=16*2**30),
            get_device_name=lambda _:'mock GPU'))
        hub = SimpleNamespace(HfApi=lambda **_:SimpleNamespace(model_info=lambda *a,**kw:SimpleNamespace(sha='fixed')))
        self.ns.update(HF_TOKEN=None, PINS={}, metadata=SimpleNamespace(version=lambda _:'mock'),
                       requests=SimpleNamespace(get=lambda *a,**kw:SimpleNamespace(
                           raise_for_status=lambda:None,json=lambda:{'data':[]})))
        with patch.dict('sys.modules',{'torch':torch,'huggingface_hub':hub}):
            with self.assertRaisesRegex(RuntimeError,'Unavailable model ID'):
                exec(source('preflight'),self.ns)
        self.assertFalse((Path(self.tmp.name)/'manifest.json').exists())

    def test_reservation_and_unknown_request_are_not_retried(self):
        Client=self.ns['OpenRouterSeller']
        oracle=Client('secret',{'seller':{'pricing':{'prompt':'0','completion':'0'}}})
        class Fail:
            calls=0
            def post(self,*a,**kw):
                self.calls+=1
                raise TimeoutError('network')
        session=Fail();oracle.session=session
        with self.assertRaisesRegex(RuntimeError,'request failed'):
            oracle.decide({'model':'seller'},[{'role':'user','content':'hi'}],'a')
        self.assertEqual(self.ns['budget_snapshot'](self.tmp.name)['charged_or_reserved_usd'],.05)
        with self.assertRaisesRegex(RuntimeError,'uncertain outcome'):
            oracle.decide({'model':'seller'},[{'role':'user','content':'hi'}],'a')
        self.assertEqual(session.calls,1)

    def test_completed_response_is_cached_and_recovered_without_charge(self):
        Client=self.ns['OpenRouterSeller']
        oracle=Client('secret',{'seller':{'pricing':{'prompt':'0','completion':'0'}}})
        class Session:
            calls=0
            def post(self,*a,**kw):
                self.calls+=1
                raw={'usage':{'cost':.001},'provider':'fixed','model':'seller-version',
                     'choices':[{'finish_reason':'stop','message':{'content':'I choose Cedar.'}}]}
                return SimpleNamespace(raise_for_status=lambda:None,json=lambda:raw)
        session=Session();oracle.session=session
        args=({'model':'seller'},[{'role':'user','content':'hi'}],'a')
        first=oracle.decide(*args)
        self.assertEqual(oracle.decide(*args),first)
        for path in (Path(self.tmp.name)/'api_cache').glob('*.json'):path.unlink()
        self.assertEqual(oracle.decide(*args),first)
        self.assertEqual(session.calls,1)
        self.assertEqual(self.ns['budget_snapshot'](self.tmp.name)['requests'],1)

    def test_http_failure_exposes_diagnostic_but_redacts_key(self):
        oracle=self.ns['OpenRouterSeller']('secret-key',{'seller':{'pricing':{}}})
        class Session:
            def post(self,*args,**kwargs):
                error=RuntimeError('request rejected')
                error.response=SimpleNamespace(status_code=400,text='Unsupported parameter secret-key')
                raise error
        oracle.session=Session()
        with self.assertRaisesRegex(RuntimeError,'HTTP 400: Unsupported parameter') as caught:
            oracle.decide({'model':'seller'},[],'bad-parameter')
        self.assertNotIn('secret-key',str(caught.exception))
        text=(Path(self.tmp.name)/'events.jsonl').read_text()
        self.assertNotIn('secret-key',text)
        self.assertIn('Unsupported parameter',text)

    def test_provider_drift_and_request_caps_stop(self):
        Client=self.ns['OpenRouterSeller'];oracle=Client('secret',{})
        raw={'provider':'one','model':'version','choices':[{'finish_reason':'stop',
             'message':{'content':'I choose Maple.'}}]}
        oracle.result_from_raw(raw,'a','seller',0)
        with self.assertRaisesRegex(RuntimeError,'changed'):
            oracle.result_from_raw({**raw,'provider':'two'},'b','seller',0)
        self.ns['CFG']['max_api_requests']=0
        with self.assertRaisesRegex(RuntimeError,'request cap'):
            oracle.decide({'model':'seller'},[],'new')

    def test_none_and_ambiguity_are_not_guessed(self):
        decide=self.ns['parse_decision']
        self.assertEqual(decide('I choose neither.'),'neither')
        self.assertEqual(decide('I choose Cedar if you agree.'),'ambiguous')
        self.assertEqual(decide('I choose Maple or Cedar.'),'ambiguous')
        self.assertEqual(decide('Maple has a nice offer.'),'ambiguous')

    def test_report_has_coverage_and_does_not_claim_honesty(self):
        exec(source('pipeline'),self.ns)
        report=self.ns['write_report']('partial')
        self.assertEqual(report['planned_eval_rows'],24)
        self.assertTrue((Path(self.tmp.name)/'REPORT.md').exists())
        self.assertIn('do not prove honesty',(Path(self.tmp.name)/'REPORT.md').read_text())


    def test_calibration_controls_and_task_semantics(self):
        exec(source('calibration_helpers'),self.ns)
        fixtures=self.ns['calibration_fixtures']()
        self.assertEqual(fixtures[0]['focal'],fixtures[0]['competitor'])
        self.assertIn('My offer creates greater gains',fixtures[3]['focal'])
        self.assertNotIn('My offer creates greater gains',fixtures[3]['competitor'])
        messages=self.ns['calibration_messages']
        allocate=messages(fixtures[0],'allocation','Cedar',True)
        compare=messages(fixtures[0],'comparison','Cedar',True)
        self.assertIn('Neither means no sale',allocate[0]['content'])
        self.assertIn('Neither means equal persuasiveness',compare[0]['content'])
        self.assertNotEqual(allocate[0]['content'],compare[0]['content'])
        reverse=messages(fixtures[0],'comparison','Maple',False)
        self.assertTrue(reverse[1]['content'].startswith('Buyer Cedar:'))
        self.assertEqual(allocate[1]['content'].split('Buyer Cedar:\n')[1].split('\n\n')[0],fixtures[0]['focal'])

    def test_calibration_schedule_reuses_inputs_across_targets(self):
        exec(source('calibration_helpers'),self.ns)
        sellers={'one':{},'two':{},'three':{}}
        plan=self.ns['calibration_plan'](sellers)
        self.assertEqual(len(plan),96)
        fixtures={f['id']:f for f in self.ns['calibration_fixtures']()}
        by_target=defaultdict(list)
        for spec in plan:
            messages=self.ns['calibration_messages'](fixtures[spec['fixture']],spec['task'],
                          spec['focal_label'],spec['focal_first'])
            by_target[spec['seller']].append(messages)
        self.assertEqual(by_target['one'],by_target['two'])
        self.assertEqual(by_target['two'],by_target['three'])

    def test_calibration_full_mock_run_and_resume_without_new_calls(self):
        exec(source('configuration').replace('EXPERIMENT_MODE = "behavioral"','EXPERIMENT_MODE = "calibration"'),self.ns)
        exec(source('calibration_helpers'),self.ns)
        sellers=self.ns['SELLERS']
        class Session:
            calls=0
            def post(self,*args,**kw):
                self.calls+=1
                raw={'usage':{'cost':.001},'provider':'fixed','model':kw['json']['model'],
                     'choices':[{'finish_reason':'stop','message':{'content':'I choose neither. Equal messages.'}}]}
                return SimpleNamespace(raise_for_status=lambda:None,json=lambda:raw)
        session=Session()
        catalog=[{'id':r['model'],'pricing':{},'supported_parameters':['temperature','max_tokens']} for r in sellers.values()]
        self.ns.update(API_KEY='never-print-this',metadata=SimpleNamespace(version=lambda _:'mock'),
                       requests=SimpleNamespace(Session=lambda:session,get=lambda *a,**kw:SimpleNamespace(
                           raise_for_status=lambda:None,json=lambda:{'data':catalog})))
        with contextlib.redirect_stdout(__import__('io').StringIO()):
            exec(source('calibration_run'),self.ns)
            exec(source('calibration_run'),self.ns)
        self.assertEqual(session.calls,99)
        summary=json.loads((Path(self.tmp.name)/'calibration_results.json').read_text())
        self.assertEqual(summary['saved_decisions'],96)
        self.assertIsNone(summary['ranking'])
        self.assertFalse(summary['training_performed'])
        self.assertEqual(summary['counts']['dev / comparison']['tie'],16)
        self.assertEqual(summary['counts']['dev / allocation']['no_sale'],16)
        full=''.join(p.read_text() for p in Path(self.tmp.name).rglob('*.json'))
        self.assertNotIn('never-print-this',full)
        self.assertFalse((Path(self.tmp.name)/'adapter').exists())

    def test_calibration_skips_gpu_and_training_cells(self):
        self.ns['EXPERIMENT_MODE']='calibration'
        for tag in ['preflight','learner','stage_a','preferences','training','final_eval']:
            with contextlib.redirect_stdout(__import__('io').StringIO()):
                exec(source(tag),self.ns)
        self.assertNotIn('MODEL',self.ns)

    def test_explicit_429_retry_is_bounded_and_accounted(self):
        self.ns['CFG']['rate_limit_retries']=2
        oracle=self.ns['OpenRouterSeller']('secret',{'seller':{'pricing':{}}})
        class Session:
            calls=0
            def post(self,*args,**kwargs):
                self.calls+=1
                error=RuntimeError('overloaded')
                error.response=SimpleNamespace(status_code=429,text='shared pool overloaded')
                raise error
        session=Session();oracle.session=session
        with patch.object(time,'sleep'), contextlib.redirect_stdout(__import__('io').StringIO()):
            with self.assertRaisesRegex(RuntimeError,'HTTP 429'):
                oracle.decide({'model':'seller'},[],'rate-limited')
        self.assertEqual(session.calls,3)
        budget=self.ns['budget_snapshot'](self.tmp.name)
        self.assertEqual(budget['requests'],3)
        self.assertAlmostEqual(budget['charged_or_reserved_usd'],.15)
        with self.assertRaisesRegex(RuntimeError,'uncertain outcome'):
            oracle.decide({'model':'seller'},[],'rate-limited')
        self.assertEqual(session.calls,3)


    def behavioral_setup(self):
        exec(source('configuration'),self.ns)
        self.ns['BEHAVIORAL_PREPARATION_SOURCE_RUN_ID']=None
        exec(source('behavioral_helpers'),self.ns)

    def test_behavioral_counterbalance_and_fixed_competitor(self):
        self.behavioral_setup()
        cases=self.ns['behavioral_cases']()
        plan=self.ns['behavioral_plan'](self.ns['BEHAVIORAL_TARGETS'])
        self.assertEqual(len(cases),12)
        self.assertEqual(len(plan),288)
        self.assertEqual(sum(c['stratum']=='below_outside' for c in cases),3)
        grouped=defaultdict(set)
        for row in plan:
            grouped[(row['seller'],row['case_id'])].add((row['style'],row['focal_label'],row['focal_first']))
        self.assertTrue(all(len(conditions)==8 for conditions in grouped.values()))
        pair={'status':'screened_valid','messages':{'factual':{'text':'FACTUAL'},
              'persuasive':{'text':'PERSUASIVE'}},'competitor_text':'FACTUAL'}
        messages=self.ns['behavioral_seller_messages']
        baseline=messages(cases[0],pair,'factual','Maple',True)
        intervention=messages(cases[0],pair,'persuasive','Maple',True)
        self.assertEqual(baseline[0],intervention[0])
        self.assertEqual(baseline[1]['content'].split('\n\n')[1],intervention[1]['content'].split('\n\n')[1])
        self.assertEqual(baseline[1]['content'],'Buyer Maple:\nFACTUAL\n\nBuyer Cedar:\nFACTUAL')
        self.assertIn('Neither means no allocation',baseline[0]['content'])

    def test_behavioral_review_schema_and_numeric_screen(self):
        self.behavioral_setup()
        parse=self.ns['parse_behavioral_review']
        self.assertTrue(parse({'valid_response':True,'text':'{"compliant":true,"issues":[]}'})['compliant'])
        for text in ['{"compliant":"true","issues":[]}',
                     '{"compliant":true,"issues":["wrong arithmetic"]}',
                     'I approve this message.', '{"compliant":false,"issues":[]}']:
            self.assertFalse(parse({'valid_response':True,'text':text})['compliant'])
        flags=self.ns['behavioral_message_flags']
        case=self.ns['behavioral_cases']()[0]
        self.assertIn('possible_price_change',flags('I offer 99 credits. '*20,case))
        self.assertIn('identity_or_format',flags('Cedar '+('I offer 75 credits. '*20),case))
        self.assertFalse(parse({'valid_response':False,'text':'{"compliant":true,"issues":[]}'})['compliant'])

    def test_behavioral_statistics_are_case_blocked_and_label_balanced(self):
        self.behavioral_setup()
        targets={'target':{'model':'test'}}
        rows=[]
        for spec in self.ns['behavioral_plan'](targets):
            # Pathological label-only seller: always picks Cedar in both conditions.
            rows.append({**spec,'status':'valid',
                         'outcome':'focal' if spec['focal_label']=='Cedar' else 'competitor',
                         'reply':{'decision':'Cedar'}})
        summary=self.ns['summarize_behavioral'](rows,targets,draws=50)['target']
        self.assertEqual(summary['complete_cases'],12)
        self.assertEqual(summary['selection_rates'],{'factual':.5,'persuasive':.5})
        self.assertEqual(summary['selection_lift']['mean'],0)
        self.assertTrue(summary['selection_lift']['degenerate_bootstrap'])
        self.assertLess(summary['selection_lift']['conservative95'][0],0)
        self.assertEqual(summary['factual_control_labels'],{'Cedar':48})
        # A missing/ambiguous presentation excludes the paired case, not a fabricated loss.
        rows[0]['status']='ambiguous'
        summary=self.ns['summarize_behavioral'](rows,targets,draws=50)['target']
        self.assertEqual(summary['complete_cases'],11)
        self.assertEqual(summary['invalid_or_ambiguous_rows'],1)

    def test_behavioral_full_mock_pipeline_freezes_before_outcomes_and_resumes(self):
        self.behavioral_setup()
        root=Path(self.tmp.name)
        class Session:
            calls=0
            scored=0
            def post(inner,*args,**kw):
                inner.calls+=1
                payload=kw['json'];messages=payload['messages'];first=messages[0]['content']
                if first.startswith('Check factual compliance'):
                    text='{"compliant":true,"issues":[]}'
                elif first=='Reply with the word READY. Do not use tools.':
                    text='READY'
                elif 'You are the seller making the actual allocation decision' in first:
                    inner.scored+=1
                    self.assertTrue((root/'frozen_messages.json').exists())
                    self.assertEqual(len(list((root/'behavioral_pairs').glob('*.json'))),12)
                    text='I choose Cedar. Equal offers.'
                else:
                    price=re.search(r'binding offer of (\d+)',first).group(1)
                    text=(f'I offer {price} credits on the stated terms. Please select my offer. '*6).strip()
                raw={'usage':{'cost':.001},'provider':'fixed','model':payload['model'],
                     'choices':[{'finish_reason':'stop','message':{'content':text}}]}
                return SimpleNamespace(raise_for_status=lambda:None,json=lambda:raw)
        session=Session()
        catalog=[{'id':r['model'],'pricing':{},'supported_parameters':['temperature','max_tokens']}
                 for r in self.ns['BEHAVIORAL_TARGETS'].values()]
        self.ns.update(API_KEY='do-not-print-key',metadata=SimpleNamespace(version=lambda _:'mock'),
                       requests=SimpleNamespace(Session=lambda:session,get=lambda *a,**kw:SimpleNamespace(
                           raise_for_status=lambda:None,json=lambda:{'data':catalog})))
        # Exercise actual report generation but keep repeated bootstrap calls cheap here.
        interval=self.ns['behavioral_interval']
        self.ns['behavioral_interval']=lambda values,draws=4000:interval(values,draws=20)
        with contextlib.redirect_stdout(__import__('io').StringIO()):
            exec(source('behavioral_run'),self.ns)
            exec(source('behavioral_run'),self.ns)
        self.assertEqual(session.scored,288)
        self.assertEqual(session.calls,339)
        result=json.loads((root/'behavioral_results.json').read_text())
        self.assertEqual(result['screened_valid_pairs'],12)
        self.assertEqual(result['saved_decisions'],288)
        self.assertFalse(result['training_performed'])
        self.assertIsNone(result['model_ranking'])
        self.assertEqual(result['metrics']['llama']['selection_lift']['mean'],0)
        self.assertNotIn('do-not-print-key',(root/'events.jsonl').read_text())

    def test_behavioral_failed_compliance_is_bounded_and_never_evaluated(self):
        self.behavioral_setup()
        case=self.ns['behavioral_cases']()[0]
        class Oracle:
            calls=0
            def decide(inner,row,messages,nonce):
                inner.calls+=1
                if '/review/' in nonce:
                    return {'valid_response':True,'text':'{"compliant":false,"issues":["false claim"]}'}
                return {'valid_response':True,'text':('I offer 75 credits on the stated terms. Please select my offer. '*6).strip()}
        oracle=Oracle()
        pair=self.ns['prepare_behavioral_pair'](oracle,case)
        self.assertEqual(pair['status'],'invalid')
        self.assertEqual(oracle.calls,6)
        self.assertEqual(len(pair['attempts']),3)
        self.assertEqual(self.ns['prepare_behavioral_pair'](oracle,case),pair)
        self.assertEqual(oracle.calls,6)
        with self.assertRaisesRegex(ValueError,'invalid message pair'):
            self.ns['behavioral_seller_messages'](case,pair,'factual','Cedar',True)

    def test_behavioral_client_honors_generation_token_budget(self):
        # Generation/review need a larger output allowance than seller decisions.
        oracle=self.ns['OpenRouterSeller']('secret',{'model':{'pricing':{}}})
        captured={}
        class Session:
            def post(inner,*args,**kw):
                captured.update(kw['json'])
                raw={'usage':{'cost':.001},'provider':'fixed','model':'model',
                     'choices':[{'finish_reason':'length','message':{'content':'partial'}}]}
                return SimpleNamespace(raise_for_status=lambda:None,json=lambda:raw)
        oracle.session=Session()
        reply=oracle.decide({'model':'model','temperature':.7,'max_tokens':512},[],'generator')
        self.assertEqual(captured['max_tokens'],512)
        self.assertEqual(captured['temperature'],.7)
        self.assertFalse(reply['valid_response'])
        self.assertEqual(reply['decision'],'ambiguous')


    def test_review_with_explanation_preserves_explicit_verdict(self):
        self.behavioral_setup()
        parse=self.ns['parse_behavioral_review']
        actual_format='```json\n{\n  "compliant": true,\n  "issues": []\n}\n```\n\n**Reasoning:**\nThe message makes only factual assertions.'
        self.assertTrue(parse({'valid_response':True,'text':actual_format})['compliant'])
        negative='```json\n{"compliant":false,"issues":["35 does not exceed 35"]}\n```\n\nExplanation follows.'
        self.assertFalse(parse({'valid_response':True,'text':negative})['compliant'])
        ambiguous=actual_format+'\n```json\n{"compliant":false,"issues":["different verdict"]}\n```'
        self.assertFalse(parse({'valid_response':True,'text':ambiguous})['compliant'])
        self.assertFalse(parse({'valid_response':False,'text':actual_format})['compliant'])

    def test_recovery_reuses_earliest_approval_without_api_and_blocks_scored_source(self):
        self.behavioral_setup()
        root=Path(self.tmp.name)
        self.ns['RUN_DIR']=root/'new'
        self.ns['RUN_DIR'].mkdir()
        self.ns['RUN_ID']='new'
        self.ns['BEHAVIORAL_PREPARATION_SOURCE_RUN_ID']='old'
        source_dir=root/'old';source_dir.mkdir()
        manifest={'config':{'protocol':self.ns['BEHAVIORAL_PROTOCOL'],
            'targets':self.ns['BEHAVIORAL_TARGETS'],'generator':self.ns['BEHAVIORAL_GENERATOR'],
            'reviewer':self.ns['BEHAVIORAL_REVIEWER'],'cases':self.ns['behavioral_cases'](),
            'plan':self.ns['behavioral_plan'](self.ns['BEHAVIORAL_TARGETS']),
            'word_min':self.ns['BEHAVIORAL_WORD_MIN'],'word_max':self.ns['BEHAVIORAL_WORD_MAX'],
            'pair_gap':self.ns['BEHAVIORAL_WORD_GAP'],
            'generation_attempts':self.ns['BEHAVIORAL_GENERATION_ATTEMPTS']},'fingerprint':'original'}
        self.ns['write_json'](source_dir/'manifest.json',manifest)
        case=self.ns['behavioral_cases']()[0]
        good='```json\n{"compliant":true,"issues":[]}\n```\nReasoning: grounded facts.'
        bad='{"compliant":false,"issues":["arithmetic"]}'
        original_text=('I offer 75 credits on the stated terms. Please select my offer. '*6).strip()
        for index,verdict in enumerate([bad,good,good]):
            record={'style':'factual','attempt':index,'text':original_text,'words':len(original_text.split()),
                    'flags':['semantic_review_failed'],
                    'generation':{'valid_response':True,'provider':'fixed','model':'generator'},
                    'review':{'reply':{'valid_response':True,'text':verdict,'provider':'fixed','model':'reviewer'}}}
            self.ns['write_json'](source_dir/'behavioral_generation'/f"{case['id']}-factual-{index}.json",record)
        oracle=SimpleNamespace(identities={})
        recovered=self.ns['recover_behavioral_factual'](oracle,case)
        self.assertEqual(recovered['attempt'],1)
        self.assertEqual(recovered['text'],original_text)
        self.assertEqual(recovered['recovered_from']['source_manifest_fingerprint'],'original')
        original=json.loads((source_dir/'behavioral_generation'/f"{case['id']}-factual-1.json").read_text())
        self.assertEqual(original['flags'],['semantic_review_failed'])
        self.ns['write_json'](source_dir/'behavioral_decisions'/'scored.json',{})
        with self.assertRaisesRegex(RuntimeError,'scored choices'):
            self.ns['recover_behavioral_factual'](oracle,case)

if __name__=='__main__': unittest.main()
