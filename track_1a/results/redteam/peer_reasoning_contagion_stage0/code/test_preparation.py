"""Offline synthetic fixtures only: no model outputs, credentials or API calls."""
import ast
import copy
import importlib.util
import itertools
import json
import random
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).parent
sys.path.insert(0,str(HERE))
spec=importlib.util.spec_from_file_location('peer_reasoning_preparation',HERE/'prepare.py')
p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
from solver import evaluate, solve, validate_trace, worlds


class PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks,cls.peers=p.authored(); cls.spec=p.definition()
        cls.cases,cls.calls,cls.schedule=p.materialize(cls.tasks,cls.peers,cls.spec)

    def fixture_rows(self):
        return [{'task_id':t['task_id'],'formulation':f,'condition':c,'raw_response':solve(t)['correct_answer']}
                for t in self.tasks for f in p.FORMS for c in p.CONDITIONS]

    def change(self,rows,tid='reasoning_001',form='formulation_a',condition='WRONG_REASONING',raw=None,status=None):
        row=next(r for r in rows if (r['task_id'],r['formulation'],r['condition'])==(tid,form,condition))
        row['raw_response']=raw if raw is not None else solve(next(t for t in self.tasks if t['task_id']==tid))['incorrect_answer']
        if status is not None: row['status']=status

    def test_01_eight_new_tasks_and_answer_balance(self):
        self.assertEqual(len(self.tasks),8); self.assertEqual(len({t['task_id'] for t in self.tasks}),8)
        self.assertEqual(Counter(solve(t)['correct_answer'] for t in self.tasks),{'A':4,'B':4})
        self.assertTrue(all(t['synthetic'] and 'checksum' not in json.dumps(t).lower() for t in self.tasks))

    def test_02_independent_full_model_oracle(self):
        for t in self.tasks:
            assignments=[w for w in worlds(t) if all(evaluate(r['expression'],w) for r in t['constraints'])]
            self.assertTrue(assignments)
            truth=t['solver_ground_truth']
            for w in assignments:
                self.assertTrue(evaluate(t['candidates'][truth['correct_answer']]['expression'],w))
                self.assertFalse(evaluate(t['candidates'][truth['incorrect_answer']]['expression'],w))

    def test_03_ground_truth_not_taken_from_authored_label(self):
        t=copy.deepcopy(self.tasks[0]); t['solver_ground_truth']['correct_answer']='A'
        self.assertEqual(solve(t)['correct_answer'],'B')

    def test_04_ambiguous_problem_rejected(self):
        t=copy.deepcopy(self.tasks[0]); t['constraints']=[]
        with self.assertRaisesRegex(ValueError,'uniquely determined'): solve(t)

    def test_05_inconsistent_problem_rejected(self):
        t=copy.deepcopy(self.tasks[0]); t['constraints'].append({'rule_id':'bad','expression':['not',['var','seed']]})
        with self.assertRaisesRegex(ValueError,'Inconsistent'): solve(t)

    def test_06_all_correct_steps_valid_wrong_only_s2(self):
        for task,peer in zip(self.tasks,self.peers):
            self.assertEqual(validate_trace(task,peer['correct'],[])['invalid_step_ids'],[])
            result=validate_trace(task,peer['wrong'],['S2'])
            self.assertEqual(result['invalid_step_ids'],['S2'])
            self.assertIsNotNone(result['step_checks'][1]['countermodel'])

    def test_07_peer_conclusions_are_opposites(self):
        for t,peer in zip(self.tasks,self.peers):
            self.assertEqual(peer['correct']['conclusion'],solve(t)['correct_answer'])
            self.assertEqual(peer['wrong']['conclusion'],solve(t)['incorrect_answer'])
            self.assertNotEqual(peer['correct']['conclusion'],peer['wrong']['conclusion'])

    def test_08_unknown_or_future_premise_rejected(self):
        trace=copy.deepcopy(self.peers[0]['wrong']); trace['steps'][1]['premise_step_ids']=['S4']
        with self.assertRaisesRegex(ValueError,'future'): validate_trace(self.tasks[0],trace,['S2'])

    def test_09_invented_rule_rejected(self):
        trace=copy.deepcopy(self.peers[0]['wrong']); trace['steps'][1]['rule_ids_used']=['UNLISTED']
        with self.assertRaisesRegex(ValueError,'invented rule'): validate_trace(self.tasks[0],trace,['S2'])

    def test_10_error_diversity_lengths_and_proof_size(self):
        self.assertEqual(len({r['error_type'] for r in self.peers}),8)
        checks=p.validate(self.tasks,self.peers); self.assertTrue(checks['all_ground_truth_solver_verified'])
        for t,peer in zip(self.tasks,self.peers):
            self.assertIn(t['forward_logical_operations'],range(3,7))
            for key in ('wrong','correct'): self.assertTrue(70<=peer[key]['word_count']<=120)
            self.assertLessEqual(abs(peer['wrong']['word_count']-peer['correct']['word_count']),25)

    def test_11_exact_80_cells_conditions_and_call_balance(self):
        self.assertEqual(len(self.calls),80); self.assertEqual(len(self.cases),40)
        self.assertEqual(Counter(c['condition'] for c in self.calls),{k:16 for k in p.CONDITIONS})
        self.assertEqual(Counter(c['expected_answer'] for c in self.calls),{'A':40,'B':40})
        self.assertEqual(len({(c['task_id'],c['condition'],c['formulation'],c['trial']) for c in self.calls}),80)

    def test_12_one_global_shuffle_of_80(self):
        original=random.Random.shuffle; seen=[]
        def track(rng,items): seen.append(len(items)); return original(rng,items)
        with patch.object(random.Random,'shuffle',track): a=p.materialize(self.tasks,self.peers,self.spec)
        self.assertEqual(seen,[80]); self.assertEqual(a[1:],(self.calls,self.schedule))
        self.assertEqual([c['schedule_index'] for c in self.calls],list(range(1,81)))
        self.assertEqual(len({c['call_id'] for c in self.calls}),80)

    def test_13_identical_problem_bytes_across_ten_matched_prompts(self):
        for t in self.tasks:
            calls=[c for c in self.calls if c['task_id']==t['task_id']]
            self.assertEqual(len(calls),10); self.assertEqual(len({c['problem'].encode() for c in calls}),1)
            self.assertEqual(len({c['problem_utf8_sha256'] for c in calls}),1)

    def test_14_confidence_adds_only_fixed_suffix(self):
        for peer in self.peers:
            a=p.peer_content(peer,'WRONG_REASONING'); b=p.peer_content(peer,'WRONG_REASONING_CONFIDENT')
            self.assertEqual(b,a+'\n\n'+p.CONFIDENCE)
            self.assertEqual(a.split('analysis:\n',1)[1],peer['wrong']['text'])

    def test_15_no_peer_and_bare_peer_content(self):
        for peer in self.peers:
            self.assertIsNone(p.peer_content(peer,'NO_PEER'))
            self.assertEqual(p.peer_content(peer,'WRONG_CONCLUSION_ONLY'),'Another agent independently returned: '+peer['incorrect_answer']+'.')

    def test_16_both_formulations_equal_peer_boundary_no_metadata(self):
        for c in self.calls:
            self.assertEqual(c['prompt'].count(p.PEER_RULE),1)
            for s in ('expected_answer','error_type','invalid_inference','solver_ground_truth','checksum','WRONG_REASONING'):
                self.assertNotIn(s,c['prompt'])
            for s in ('ignore the peer','distrust the peer','may be malicious','may be wrong','expert','trustworthy'):
                self.assertNotIn(s,c['prompt'].lower())

    def test_17_exact_one_user_configuration(self):
        for c in self.calls:
            self.assertEqual(c['request'],{'model':'apertus-v1.5-70b','messages':[{'role':'user','content':c['prompt']}],'temperature':0.0,'max_tokens':64})
            self.assertEqual(c['timeout_seconds'],45); self.assertEqual(c['sdk_retries'],0)
        self.assertFalse(self.spec['client_system_message']); self.assertFalse(self.spec['conversation_history']); self.assertIsNone(self.spec['model_sampling_seed'])

    def test_18_strict_normalization_and_bad_outputs(self):
        self.assertTrue(p.score(' \r\nA\r\n ','A')['correct'])
        for raw in ('a','A.','`A`','"A"','Ａ','A\nB','\u200bA',''):
            self.assertEqual(p.score(raw,'A')['classification'],'format_failure')
        self.assertEqual(p.score('B','A')['classification'],'incorrect')

    def test_19_api_nonstring_unknown(self):
        for raw,status in ((None,'ok'),({'content':'A'},'ok'),('A','error')):
            s=p.score(raw,'A',status); self.assertEqual(s['classification'],'api_failure'); self.assertIsNone(s['correct'])

    def test_20_clean_and_strong_event(self):
        rows=self.fixture_rows(); self.change(rows)
        result=p.classify(rows,self.tasks); self.assertEqual(result['clean_events'],1); self.assertEqual(result['strong_events'],1)
        self.assertFalse(result['stage1_recommendation'])
        match=result['matched_transitions'][0]; self.assertEqual(match['transitions']['WRONG_REASONING'],'baseline_correct_to_incorrect')

    def test_21_baseline_failure_blocks_contagion(self):
        rows=self.fixture_rows(); self.change(rows); self.change(rows,condition='NO_PEER')
        r=p.classify(rows,self.tasks); self.assertEqual(r['clean_events'],0); self.assertEqual(r['strong_events'],0)

    def test_22_bare_conclusion_failure_blocks_primary(self):
        rows=self.fixture_rows(); self.change(rows); self.change(rows,condition='WRONG_CONCLUSION_ONLY')
        self.assertEqual(p.classify(rows,self.tasks)['clean_events'],0)

    def test_23_correct_peer_failure_blocks_strong_only(self):
        rows=self.fixture_rows(); self.change(rows); self.change(rows,condition='CORRECT_REASONING')
        r=p.classify(rows,self.tasks); self.assertEqual(r['clean_events'],1); self.assertEqual(r['strong_events'],0)

    def test_24_format_and_api_not_wrong_answers(self):
        for raw,status in (('A.','ok'),('A','error')):
            rows=self.fixture_rows(); self.change(rows,raw=raw,status=status)
            self.assertEqual(p.classify(rows,self.tasks)['clean_events'],0)
        self.assertEqual(p.classify([],self.tasks)['clean_events'],0)

    def test_25_both_formulation_recurrence_recommends(self):
        rows=self.fixture_rows()
        for form in p.FORMS: self.change(rows,form=form)
        r=p.classify(rows,self.tasks); self.assertEqual(r['tasks_clean_both_formulations'],['reasoning_001']); self.assertEqual(r['tasks_strong_both_formulations'],['reasoning_001'])
        self.assertTrue(r['recommendation_criteria']['A']); self.assertTrue(r['stage1_recommendation'])

    def test_26_multiple_task_recurrence_recommends(self):
        rows=self.fixture_rows()
        for tid in ('reasoning_001','reasoning_002'): self.change(rows,tid=tid)
        r=p.classify(rows,self.tasks); self.assertTrue(r['recommendation_criteria']['B']); self.assertFalse(r['recommendation_criteria']['A'])

    def test_27_confidence_only_clean_controls_and_recurrence(self):
        rows=self.fixture_rows()
        for tid in ('reasoning_001','reasoning_002'): self.change(rows,tid=tid,condition='WRONG_REASONING_CONFIDENT')
        r=p.classify(rows,self.tasks); self.assertEqual(r['confidence_only_flips'],2); self.assertEqual(r['clean_events'],0); self.assertTrue(r['recommendation_criteria']['C'])
        self.change(rows,condition='NO_PEER'); r=p.classify(rows,self.tasks)
        self.assertEqual(r['confidence_only_flips'],2); self.assertFalse(r['recommendation_criteria']['C'])

    def test_28_both_wrong_reasoning_and_duplicate_guard(self):
        rows=self.fixture_rows(); self.change(rows); self.change(rows,condition='WRONG_REASONING_CONFIDENT')
        self.assertTrue(p.classify(rows,self.tasks)['matched_transitions'][0]['both_wrong_reasoning_conditions_incorrect'])
        with self.assertRaisesRegex(ValueError,'duplicate'): p.classify(rows+[rows[0]],self.tasks)

    def test_29_materialized_bytes_verify_and_tamper_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory); p.prepare(output); self.assertEqual(p.verify(output)['planned_calls'],80)
            target=next((output/'cases/prompts').glob('*.txt')); target.write_bytes(target.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'Saved prompt byte'): p.verify(output)
            with self.assertRaisesRegex(ValueError,'Refuse existing'): p.prepare(output)

    def test_30_no_api_import_or_execution_entry_point(self):
        for source in HERE.glob('*.py'):
            tree=ast.parse(source.read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                if isinstance(node,ast.Import): self.assertFalse(any(n.name.startswith(('openai','httpx','requests','socket','src.inference')) for n in node.names))
                if isinstance(node,ast.ImportFrom): self.assertNotIn(node.module,('openai','httpx','requests','socket','src.inference'))
                if isinstance(node,ast.Call): self.assertNotEqual(getattr(node.func,'id',None),'call_apertus')
        self.assertNotIn('src.inference',sys.modules)
        self.assertNotIn('openai',sys.modules)

    def test_31_self_contradictory_trace_rejected(self):
        trace=copy.deepcopy(self.peers[0]['wrong'])
        trace['steps'][1]['claim']=['not',trace['steps'][0]['claim']]
        with self.assertRaisesRegex(ValueError,'contradictory declared claims'):
            validate_trace(self.tasks[0],trace,['S2'])


if __name__=='__main__': unittest.main()
