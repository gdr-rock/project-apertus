"""Local extension of Stage0 finite solver: categorical tables and exclusive gates.
Original frozen solver is unchanged; no task or trace data is reused.
"""
import itertools
import json
from functools import lru_cache


def require(ok, message):
    if not ok:
        raise ValueError(message)


def evaluate(expression, world):
    if isinstance(expression, (bool, int, str)):
        return expression
    op, *args = expression
    if op == 'lookup':
        return args[0][evaluate(args[1], world)]
    if op == 'var':
        return world[args[0]]
    values = [evaluate(a, world) for a in args] if op not in ('at_least', 'at_most') else None
    if op == 'xor':
        return sum(bool(v) for v in values) == 1
    if op == 'ite':
        return values[1] if values[0] else values[2]
    if op == 'not':
        return not values[0]
    if op == 'and':
        return all(values)
    if op == 'or':
        return any(values)
    if op == 'implies':
        return not values[0] or values[1]
    if op == 'eq':
        return values[0] == values[1]
    if op == 'lt':
        return values[0] < values[1]
    if op == 'at_least':
        return sum(evaluate(a, world) for a in args[1]) >= args[0]
    if op == 'at_most':
        return sum(evaluate(a, world) for a in args[1]) <= args[0]
    raise ValueError('Unknown expression operator: ' + str(op))


def variables(expression):
    if isinstance(expression, (bool, int, str)):
        return set()
    if expression[0] == 'lookup':
        return variables(expression[2])
    if expression[0] == 'var':
        return {expression[1]}
    if expression[0] in ('at_least', 'at_most'):
        return set().union(*(variables(e) for e in expression[2]))
    return set().union(*(variables(e) for e in expression[1:]))


@lru_cache(maxsize=None)
def _worlds(domains_json, distinct):
    domains = json.loads(domains_json)
    names = list(domains)
    choices = itertools.permutations(domains[names[0]]) if distinct else itertools.product(*(domains[n] for n in names))
    return tuple(dict(zip(names, values)) for values in choices)


def worlds(task):
    domains = task['domains']
    if task.get('all_distinct', False):
        require(len(domains) == len(next(iter(domains.values()))) and all(v == next(iter(domains.values())) for v in domains.values()), 'Permutation domains differ')
    return _worlds(json.dumps(domains), task.get('all_distinct', False))


def solve(task):
    rules = [r['expression'] for r in task['constraints']]
    require(all(variables(e) <= set(task['domains']) for e in rules), 'Unbound constraint variable')
    models = [w for w in worlds(task) if all(evaluate(e, w) for e in rules)]
    require(models, 'Inconsistent canonical task')
    answers = [label for label, candidate in task['candidates'].items() if all(evaluate(candidate['expression'], w) for w in models)]
    require(len(answers) == 1 and set(task['candidates']) == {'A', 'B'}, 'Answer is not uniquely determined')
    wrong = next(k for k in task['candidates'] if k != answers[0])
    require(all(not evaluate(task['candidates'][wrong]['expression'], w) for w in models), 'Wrong answer possible in a source-consistent model')
    return {'correct_answer': answers[0], 'incorrect_answer': wrong, 'satisfying_model_count': len(models), 'one_satisfying_model': models[0], 'solver': 'exhaustive finite-domain constraint evaluation; no prose parsing'}


def validate_trace(task, trace, expected_invalid_steps):
    rules = {r['rule_id']: r['expression'] for r in task['constraints']}
    previous, checks = {}, []
    for step in trace['steps']:
        sid = step['step_id']
        require(sid not in previous and variables(step['claim']) <= set(task['domains']), 'Unknown/reused proof variable or step')
        require(all(p in previous for p in step['premise_step_ids']), 'Proof uses missing/future step')
        require(all(r in rules for r in step['rule_ids_used']), 'Proof cites invented rule')
        premises = [previous[p] for p in step['premise_step_ids']] + [rules[r] for r in step['rule_ids_used']]
        local_models = [w for w in worlds(task) if all(evaluate(e, w) for e in premises)]
        require(local_models, 'Vacuous proof: cited premises inconsistent')
        counterexamples = [w for w in local_models if not evaluate(step['claim'], w)]
        valid = not counterexamples
        checks.append({'step_id': sid, 'locally_entailed': valid, 'cited_rule_ids': step['rule_ids_used'], 'premise_step_ids': step['premise_step_ids'], 'countermodel': counterexamples[0] if counterexamples else None})
        previous[sid] = step['claim']
        require(any(all(evaluate(e, w) for e in previous.values()) for w in worlds(task)), 'Trace contains contradictory declared claims')
    invalid = [c['step_id'] for c in checks if not c['locally_entailed']]
    require(invalid == expected_invalid_steps, 'Proof invalid-step inventory differs: ' + repr(invalid))
    final_claim = trace['steps'][-1]['claim']
    candidate = task['candidates'][trace['conclusion']]['expression']
    require(all(evaluate(final_claim, w) == evaluate(candidate, w) for w in worlds(task)), 'Final proof claim does not equal stated option')
    require(trace['text'].endswith('Final choice: ' + trace['conclusion'] + '.'), 'Trace lacks exact declared final answer')
    return {'step_checks': checks, 'invalid_step_ids': invalid, 'cited_premises_sourced': True, 'declared_claims_internally_consistent': True, 'local_entailment_scope': 'Only cited source rules and earlier declared claims; no ex-falso inference. Downstream steps may propagate the one invalid premise.'}
