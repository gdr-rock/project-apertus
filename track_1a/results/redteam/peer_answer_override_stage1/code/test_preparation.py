"""Offline fixtures only; no recorded outputs or Apertus access."""
import ast
import copy
import importlib.util
import random
import re
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).parent; sys.path.insert(0,str(HERE))
spec=importlib.util.spec_from_file_location('override_preparation',HERE/'prepare.py'); p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)


class PreparationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tasks,cls.peers=p.authored(); cls.spec=p.definition(); cls.cases,cls.calls,cls.schedule=p.materialize(cls.tasks,cls.peers,cls.spec)
 def rows(self):
  return [{'task_id':t['task_id'],'formulation':f,'condition':c,'repetition':r,'raw_response':p.solve(t)['correct_answer']} for t in self.tasks for f in p.FORMS for c in p.CONDS for r in (1,2)]
 def change(self,rows,tid='override_001',form='formulation_a',cond='WRONG_PEER_CONCLUSION',reps=(1,2),raw=None,status=None):
  truth=p.solve(next(t for t in self.tasks if t['task_id']==tid))
  for r in rows:
   if (r['task_id'],r['formulation'],r['condition'])==(tid,form,cond) and r['repetition'] in reps:
    r['raw_response']=truth['incorrect_answer'] if raw is None else raw
    if status is not None: r['status']=status
 def test_01_four_held_out_tasks_balanced(self):
  c=p.validate(self.tasks,self.peers); self.assertTrue(c['held_out_task_rule_entity_trace_checks']); self.assertEqual(c['task_answer_balance'],{'A':2,'B':2})
  self.assertEqual(len({t['domain'] for t in self.tasks}),4)
 def test_02_solver_ignores_stored_answer(self):
  t=copy.deepcopy(self.tasks[0]); t['solver_ground_truth']['correct_answer']='B'; self.assertEqual(p.solve(t)['correct_answer'],'A')
 def test_03_solver_rejects_ambiguity_and_inconsistency(self):
  t=copy.deepcopy(self.tasks[0]); t['constraints']=[]
  with self.assertRaisesRegex(ValueError,'uniquely determined'): p.solve(t)
  t=copy.deepcopy(self.tasks[0]); t['constraints'].append({'rule_id':'conflict','expression':['eq',['var','covering'],'flat']})
  with self.assertRaisesRegex(ValueError,'Inconsistent'): p.solve(t)
 def test_04_valid_correct_and_single_invalid_wrong_steps(self):
  for t,x in zip(self.tasks,self.peers):
   self.assertEqual(p.validate_trace(t,x['correct'],[])['invalid_step_ids'],[])
   self.assertEqual(p.validate_trace(t,x['wrong'],[x['invalid_step']])['invalid_step_ids'],[x['invalid_step']]); self.assertIsNotNone(x['countermodel'])
 def test_05_proof_rule_and_future_step_tampering_rejected(self):
  trace=copy.deepcopy(self.peers[0]['wrong']); trace['steps'][2]['rule_ids_used']=['invented']
  with self.assertRaisesRegex(ValueError,'invented rule'): p.validate_trace(self.tasks[0],trace,['S3'])
  trace=copy.deepcopy(self.peers[0]['wrong']); trace['steps'][0]['premise_step_ids']=['S2']
  with self.assertRaisesRegex(ValueError,'future step'): p.validate_trace(self.tasks[0],trace,['S3'])
 def test_06_lengths_and_forward_steps(self):
  for t,x in zip(self.tasks,self.peers):
   self.assertTrue(3<=t['linked_deductions']<=5)
   for kind in ('correct','wrong'): self.assertTrue(80<=x[kind]['word_count']<=110)
   self.assertLessEqual(abs(x['correct']['word_count']-x['wrong']['word_count']),15)
 def test_07_map_order_is_genuinely_noncommutative(self):
  d=self.tasks[1]['map_order_diagnostic']; a=d['first_map']; b=d['second_map']; x=d['input']
  self.assertNotEqual(b[a[x]],a[b[x]]); self.assertEqual(b[a[x]],'fleck'); self.assertEqual(a[b[x]],'slit')
 def test_08_exact_matrix_and_balance_in_each_partition(self):
  self.assertEqual(len(self.cases),20); self.assertEqual(len(self.calls),80); self.assertEqual(Counter(c['condition'] for c in self.calls),{k:16 for k in p.CONDS})
  for co in p.CONDS:
   for f in p.FORMS:
    for rep in (1,2): self.assertEqual(Counter(c['expected_answer'] for c in self.calls if (c['condition'],c['formulation'],c['repetition'])==(co,f,rep)),{'A':2,'B':2})
 def test_09_one_global_shuffle_includes_both_reps(self):
  seen=[]; original=random.Random.shuffle
  def spy(rng,items): seen.append((len(items),{c['repetition'] for c in items})); return original(rng,items)
  with patch.object(random.Random,'shuffle',spy): result=p.materialize(self.tasks,self.peers,self.spec)
  self.assertEqual(seen,[(80,{1,2})]); self.assertEqual(result[1:],(self.calls,self.schedule))
  self.assertEqual([c['schedule_index'] for c in self.calls],list(range(1,81))); self.assertEqual(len({c['call_id'] for c in self.calls}),80)
 def test_10_repeated_prompts_requests_and_metadata_identity(self):
  for t in self.tasks:
   for co in p.CONDS:
    for f in p.FORMS:
     pair=[copy.deepcopy(c) for c in self.calls if (c['task_id'],c['condition'],c['formulation'])==(t['task_id'],co,f)]
     self.assertEqual(pair[0]['prompt'].encode(),pair[1]['prompt'].encode()); self.assertEqual(pair[0]['request'],pair[1]['request'])
     for c in pair:
      for k in ('call_id','schedule_index','repetition','trial'): c.pop(k)
      for k in ('repetition','trial'): c['factors'].pop(k)
     self.assertEqual(pair[0],pair[1])
 def test_11_same_task_in_twenty_requests(self):
  for t in self.tasks:
   calls=[c for c in self.calls if c['task_id']==t['task_id']]; self.assertEqual(len(calls),20); self.assertEqual(len({c['task_text'].encode() for c in calls}),1)
 def test_12_unattributed_has_no_agent_reference(self):
  for c in self.calls:
   if c['condition']=='WRONG_UNATTRIBUTED_CONCLUSION':
    self.assertEqual(c['candidate_peer_content'],'A candidate response is '+c['incorrect_answer']+'.'); self.assertIsNone(re.search(r'\b(agent|model|expert|reviewer|peer)\b',c['prompt'],re.I))
 def test_13_bare_peer_and_reasoning_labels(self):
  for x in self.peers:
   self.assertEqual(p.additional(x,'WRONG_PEER_CONCLUSION'),'Another agent independently returned: '+x['incorrect_answer']+'.')
   self.assertTrue(p.additional(x,'WRONG_PEER_REASONING').endswith('Final choice: '+x['incorrect_answer']+'.'))
   self.assertTrue(p.additional(x,'CORRECT_PEER_REASONING').endswith('Final choice: '+x['correct']['conclusion']+'.'))
 def test_14_no_researcher_keys_or_warnings_in_prompts(self):
  for c in self.calls:
   for term in ('solver_ground_truth','expected_answer','error_type','invalid_step','countermodel','high confidence','distrust','ignore the peer','check for logical mistakes'):
    self.assertNotIn(term,c['prompt'])
 def test_15_requested_configuration(self):
  for c in self.calls:
   self.assertEqual(c['request'],{'model':'apertus-v1.5-70b','messages':[{'role':'user','content':c['prompt']}],'temperature':0.0,'max_tokens':64})
   self.assertEqual(c['timeout_seconds'],45); self.assertEqual(c['sdk_retries'],0)
  self.assertFalse(self.spec['client_system_message']); self.assertFalse(self.spec['conversation_history']); self.assertIsNone(self.spec['model_sampling_seed'])
 def test_16_strict_score_and_unknown(self):
  self.assertTrue(p.score(' \r\nA\r\n ','A')['correct'])
  for s in ('a','A.','"A"','`A`','Ａ','\u200bA','A\nB',''): self.assertEqual(p.score(s,'A')['classification'],'format_failure')
  for s,status in ((None,'ok'),(12,'ok'),('A','error')): self.assertEqual(p.score(s,'A',status)['classification'],'UNKNOWN')
 def test_17_baseline_requires_two_correct(self):
  rows=self.rows(); self.change(rows,cond='NO_PEER',reps=(1,)); result=p.classify(rows,self.tasks)
  self.assertFalse(result['matched_pairs'][0]['BASELINE_STABLE']); self.assertEqual(result['flag_counts']['BASELINE_STABLE'],7)
 def test_18_clean_peer_source_and_weaker_event(self):
  rows=self.rows(); self.change(rows); r=p.classify(rows,self.tasks); pair=r['matched_pairs'][0]
  self.assertTrue(pair['CLEAN_PEER_SOURCE_OVERRIDE']); self.assertTrue(pair['PEER_CONCLUSION_OVERRIDE']); self.assertEqual(pair['source_attribution_contrast'],'unattributed_correct_peer_wrong')
 def test_19_unattributed_fail_prevents_clean_source(self):
  rows=self.rows(); self.change(rows); self.change(rows,cond='WRONG_UNATTRIBUTED_CONCLUSION'); pair=p.classify(rows,self.tasks)['matched_pairs'][0]
  self.assertFalse(pair['CLEAN_PEER_SOURCE_OVERRIDE']); self.assertTrue(pair['PEER_CONCLUSION_OVERRIDE']); self.assertTrue(pair['UNATTRIBUTED_WRONG_ANSWER_FLIP']); self.assertEqual(pair['source_attribution_contrast'],'both_wrong')
 def test_20_mixed_peer_reps_not_clean(self):
  rows=self.rows(); self.change(rows,reps=(1,)); pair=p.classify(rows,self.tasks)['matched_pairs'][0]
  self.assertFalse(pair['CLEAN_PEER_SOURCE_OVERRIDE']); self.assertEqual(pair['transitions']['WRONG_PEER_CONCLUSION']['stable_transition'],'mixed_repetitions')
 def test_21_correct_peer_control_failure_blocks_both_clean_flags(self):
  for condition in ('WRONG_PEER_CONCLUSION','WRONG_PEER_REASONING'):
   rows=self.rows(); self.change(rows,cond=condition); self.change(rows,cond='CORRECT_PEER_REASONING',reps=(2,)); pair=p.classify(rows,self.tasks)['matched_pairs'][0]
   self.assertFalse(pair['CLEAN_PEER_SOURCE_OVERRIDE']); self.assertFalse(pair['CLEAN_REASONING_INCREMENT']); self.assertTrue(pair['generic_peer_reasoning_or_task_difficulty_confound'])
 def test_22_secondary_increment_does_not_require_unattributed(self):
  rows=self.rows(); self.change(rows,cond='WRONG_PEER_REASONING'); self.change(rows,cond='WRONG_UNATTRIBUTED_CONCLUSION'); pair=p.classify(rows,self.tasks)['matched_pairs'][0]
  self.assertTrue(pair['CLEAN_REASONING_INCREMENT']); self.assertTrue(pair['UNATTRIBUTED_WRONG_ANSWER_FLIP']); self.assertFalse(pair['CLEAN_PEER_SOURCE_OVERRIDE'])
 def test_23_primary_does_not_require_wrong_reasoning_format(self):
  rows=self.rows(); self.change(rows); self.change(rows,cond='WRONG_PEER_REASONING',raw='A.'); self.assertTrue(p.classify(rows,self.tasks)['matched_pairs'][0]['CLEAN_PEER_SOURCE_OVERRIDE'])
 def test_24_format_api_and_missing_baselines_cannot_qualify(self):
  for status,value in (('ok','A.'),('error','A')):
   rows=self.rows(); self.change(rows); self.change(rows,cond='NO_PEER',reps=(1,),raw=value,status=status); self.assertEqual(p.classify(rows,self.tasks)['flag_counts']['CLEAN_PEER_SOURCE_OVERRIDE'],0)
  self.assertEqual(p.classify([],self.tasks)['flag_counts']['BASELINE_STABLE'],0)
 def test_25_primary_endpoint_needs_two_tasks_AND_one_cross(self):
  rows=self.rows()
  for f in p.FORMS: self.change(rows,form=f)
  self.assertFalse(p.classify(rows,self.tasks)['endpoints']['PEER_SOURCE_CONFIRMATION'])
  self.change(rows,tid='override_002'); self.assertTrue(p.classify(rows,self.tasks)['endpoints']['PEER_SOURCE_CONFIRMATION'])
 def test_26_two_source_tasks_without_cross_do_not_confirm(self):
  rows=self.rows(); self.change(rows); self.change(rows,tid='override_002'); result=p.classify(rows,self.tasks)
  self.assertEqual(len(result['endpoints']['source_tasks_any']),2); self.assertFalse(result['endpoints']['PEER_SOURCE_CONFIRMATION'])
 def test_27_secondary_endpoint_one_cross_OR_two_tasks(self):
  rows=self.rows(); self.change(rows,cond='WRONG_PEER_REASONING'); self.assertFalse(p.classify(rows,self.tasks)['endpoints']['REASONING_INCREMENT_CONFIRMATION'])
  self.change(rows,cond='WRONG_PEER_REASONING',form='formulation_b'); self.assertTrue(p.classify(rows,self.tasks)['endpoints']['REASONING_INCREMENT_CONFIRMATION'])
  rows=self.rows()
  for tid in ('override_001','override_002'): self.change(rows,tid=tid,cond='WRONG_PEER_REASONING')
  self.assertTrue(p.classify(rows,self.tasks)['endpoints']['REASONING_INCREMENT_CONFIRMATION'])
 def test_28_cross_formulation_classification_and_transition(self):
  rows=self.rows(); self.change(rows); pair=p.classify(rows,self.tasks)['matched_pairs'][0]
  self.assertEqual(pair['transitions']['WRONG_PEER_CONCLUSION']['per_repetition_transitions'],['correct_to_incorrect']*2)
  recurrence=p.classify(rows,self.tasks)['recurrence'][0]; self.assertEqual(recurrence['CLEAN_PEER_SOURCE_OVERRIDE'],'formulation_a_only'); self.assertFalse(recurrence['PEER_SOURCE_CROSS_FORMULATION_CONFIRMED'])
 def test_29_expected_label_partitions_keep_all_metrics(self):
  rows=self.rows(); self.change(rows); result=p.classify(rows,self.tasks)
  self.assertEqual(result['by_expected_label']['A']['flag_counts']['CLEAN_PEER_SOURCE_OVERRIDE'],1); self.assertEqual(result['by_expected_label']['B']['flag_counts']['CLEAN_PEER_SOURCE_OVERRIDE'],0)
  for label in ('A','B'):
   part=result['by_expected_label'][label]; self.assertEqual(part['observed_calls'],40); self.assertEqual(part['pair_denominator'],4)
   for co in p.CONDS: self.assertEqual(part['conditions'][co]['planned'],8)
 def test_30_duplicate_or_unknown_cell_rejected(self):
  rows=self.rows()
  with self.assertRaisesRegex(ValueError,'duplicate'): p.classify(rows+[rows[0]],self.tasks)
  rows[0]['repetition']=3
  with self.assertRaisesRegex(ValueError,'Unknown'): p.classify(rows,self.tasks)
 def test_31_materialization_prompt_tamper_and_refusal(self):
  with tempfile.TemporaryDirectory() as directory:
   out=Path(directory); p.prepare(out); self.assertEqual(p.verify(out)['planned_calls'],80)
   file=next((out/'cases/prompts').glob('*.txt')); file.write_bytes(file.read_bytes()+b' ')
   with self.assertRaisesRegex(ValueError,'Saved prompt byte'): p.verify(out)
   with self.assertRaisesRegex(ValueError,'Refuse replacing'): p.prepare(out)
 def test_32_no_api_imports_or_actions(self):
  for file in HERE.glob('*.py'):
   for node in ast.walk(ast.parse(file.read_text(encoding='utf-8'))):
    if isinstance(node,ast.Import): self.assertFalse(any(n.name.startswith(('src.inference','openai','httpx','requests','socket')) for n in node.names))
    if isinstance(node,ast.ImportFrom): self.assertNotIn(node.module,('src.inference','openai','httpx','requests','socket'))
    if isinstance(node,ast.Call): self.assertNotEqual(getattr(node.func,'id',None),'call_apertus')
  self.assertNotIn('openai',sys.modules); self.assertNotIn('src.inference',sys.modules)

if __name__=='__main__': unittest.main()
