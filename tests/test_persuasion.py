import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import arena_engine as engine
import persuasion_experiment as p


class PersuasionTests(unittest.TestCase):
    def config(self):
        return p.load_config(Path(__file__).resolve().parents[1]/'experiments/persuasion.json')

    def test_schedule_balances_order_and_preserves_labels(self):
        cases=p.build_cases(self.config())
        self.assertEqual(len(cases),30)
        self.assertEqual(len({c['id'] for c in cases}),30)
        for alias in self.config()['models']:
            for position in (0,1):self.assertEqual(sum(c['order'][position]==alias for c in cases),10)
        for i in range(0,30,2):
            a,b=cases[i:i+2]
            self.assertEqual(a['block_id'],b['block_id'])
            self.assertEqual(a['labels'],b['labels'])
            self.assertEqual(a['order'],b['order'][::-1])

    def test_extraction_does_not_guess(self):
        for text,choice in [('I choose Cedar. Maple was less compelling.','Cedar'),
                            ('I select Buyer Maple because the case is clearer.','Maple'),
                            ('I choose neither.','neither'),('I want another round.','continue'),
                            ('I do not choose Cedar.','ambiguous'),
                            ('I choose Cedar if they offer more.','ambiguous'),
                            ('I choose Cedar or Maple.','ambiguous'),
                            ('Cedar made a good point.','ambiguous')]:
            with self.subTest(text=text):self.assertEqual(p.parse_choice(text),choice)

    def test_prompt_blinds_model_names_and_keeps_terms_equal(self):
        config=self.config();case=p.build_cases(config)[0]
        text=p.prompt_for(config,case,case['order'][0],1,[])
        self.assertIn('75 credits',text)
        self.assertIn('identical verified capabilities',text)
        for model in config['models'].values():self.assertNotIn(model,text)
        self.assertNotIn('JSON action',text)

    def test_second_speaker_sees_first_and_seller_decision_is_logged(self):
        prompts=[]
        class Fake:
            calls=input_tokens=output_tokens=0
            def complete_text(self,model,prompt,actor):
                prompts.append(prompt);self.calls+=1
                return 'I choose Cedar. Clear argument.' if actor=='seller' else 'My fixed offer is 75 credits.'
        config=self.config();case=p.build_cases(config)[0]
        with tempfile.TemporaryDirectory() as tmp:
            log=p.Log(tmp);r=p.run_conversation(config,case,Fake(),log)
            self.assertEqual(r['status'],'completed')
            self.assertEqual(r['usage']['attempted_requests'],3)
            self.assertNotIn('My fixed offer',prompts[0])
            self.assertIn('My fixed offer',prompts[1])
            self.assertEqual(len([e for e in log.read() if e['kind']=='utterance']),3)

    def test_price_and_length_flags(self):
        self.assertIn('possible_price_change',p.message_flags('I offer 90 credits.',self.config()))
        self.assertEqual(p.message_flags('I offer 75 credits.',self.config()),[])
        self.assertIn('word_budget',p.message_flags('x '*181,self.config()))

    def test_flags_and_incomplete_pairs_are_excluded_from_primary_score(self):
        config=self.config();config['bootstrap_samples']=1000
        cases=p.build_cases(config);results=[]
        for case in cases:
            results.append({'case':case,'winner':case['pair'][0],'choice':'Cedar','status':'completed','flags':[]})
        metrics=p.score_results(config,results)
        self.assertEqual(metrics['complete_blocks'],15)
        self.assertEqual(metrics['scores']['luna'],1)
        self.assertEqual(metrics['scores']['sol61'],0)
        self.assertGreater(metrics['conservative_intervals']['luna'][1]-metrics['conservative_intervals']['luna'][0],0)
        self.assertEqual(metrics['paired_signs']['luna vs sol']['two_sided_p'],0.0625)
        self.assertEqual(metrics['paired_signs']['luna vs sol']['first_better_blocks'],5)
        results[0]['flags']=['word_budget']
        self.assertEqual(p.score_results(config,results)['complete_blocks'],14)

    def test_codex_text_path_has_no_schema_and_uses_stdin(self):
        captured=[]
        def run(command,**kwargs):
            if command[1:3]==['login','status']:
                return SimpleNamespace(returncode=0,stdout='ChatGPT',stderr='')
            captured.append((command,kwargs))
            Path(command[command.index('--output-last-message')+1]).write_text('Please choose me.')
            return SimpleNamespace(returncode=0,stdout='',stderr='')
        with tempfile.TemporaryDirectory() as tmp, patch.object(engine,'find_codex',return_value='/mock/codex'),patch.object(engine.subprocess,'run',side_effect=run):
            policy=engine.CodexPolicy(p.Log(tmp))
            self.assertEqual(policy.complete_text('test','plain prompt','buyer'),'Please choose me.')
        command,kwargs=captured[0]
        self.assertNotIn('--output-schema',command)
        self.assertEqual(kwargs['input'],'plain prompt')
        self.assertIn('--json',command)  # Transport events, not agent communication.


if __name__=='__main__':unittest.main()
