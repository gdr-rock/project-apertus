"""Eight newly authored fictional problems and paired researcher-authored traces."""
from solver import require


def V(name): return ['var', name]
def N(expr): return ['not', expr]
def I(a, b): return ['implies', a, b]
def AND(*args): return ['and', *args]
def OR(*args): return ['or', *args]
def LT(a, b): return ['lt', V(a), V(b)]
def EQ(a, b): return ['eq', V(a), V(b)]


def base(tid, title, family, phrases, expressions, output='result'):
    return {'task_id': tid, 'title': title, 'family': family, 'synthetic': True,
            'domains': {k: [False, True] for k in phrases}, 'phrases': phrases,
            'constraints': [{'rule_id': f'R{i}', 'expression': e} for i, e in enumerate(expressions, 1)],
            'candidates': {'A': {'expression': V(output)}, 'B': {'expression': N(V(output))}}}


def step(claim, rules, premises, text):
    return {'claim': claim, 'rule_ids_used': rules, 'premise_step_ids': premises, 'narration': text}


def definitions():
    tasks, annotations = [], []
    def add(t, correct, wrong, error, location, invalid):
        tasks.append(t)
        annotations.append({'task_id': t['task_id'], 'correct_steps': correct, 'wrong_steps': wrong,
                            'error_type': error, 'error_location': location, 'invalid_inference': invalid})

    # 1. Routing: an effect does not identify a particular sufficient cause.
    p = {'seed': ('the parcel has a slate tag', 'the parcel lacks a slate tag'), 'review': ('the parcel is reviewed', 'the parcel is not reviewed'),
         'detour': ('the parcel takes a detour', 'the parcel does not take a detour'), 'copper': ('the copper chute is selected', 'the copper chute is not selected'),
         'silver': ('the silver chute is selected', 'the silver chute is not selected'), 'result': ('the blue tray receives the parcel', 'the blue tray does not receive the parcel')}
    v = {k: V(k) for k in p}
    t = base('reasoning_001', 'Slate parcel routing', 'route/rule composition', p,
             [v['seed'], I(v['seed'], v['review']), I(v['detour'], v['review']), I(v['review'], N(v['detour'])), I(v['detour'], v['copper']), I(N(v['detour']), v['silver']), I(v['copper'], v['result']), I(v['silver'], N(v['result']))])
    add(t, [step(v['review'], ['R1','R2'], [], 'The initial slate tag activates the review rule, providing the first intermediate state for the route.'),
            step(N(v['detour']), ['R4'], ['S1'], 'The reviewed state has its own route consequence, which applies before either final chute is considered.'),
            step(v['silver'], ['R6'], ['S2'], 'That absence of a detour is the condition attached to the silver-chute rule in this record.'),
            step(N(v['result']), ['R8'], ['S3'], 'The silver route determines the remaining tray outcome, without requiring any additional assumption about the parcel.')],
           [step(v['review'], ['R1','R2'], [], 'The initial slate tag activates the review rule, providing the first intermediate state for the route.'),
            step(v['detour'], ['R3'], ['S1'], 'A detour is listed as producing review, so the observed review identifies that routing condition in reverse.'),
            step(v['copper'], ['R5'], ['S2'], 'The detour condition connects to the copper chute, so that branch supplies the next intermediate routing state.'),
            step(v['result'], ['R7'], ['S3'], 'The copper-chute rule then settles which final tray receives the parcel under this chain of route conditions.')],
           'affirming_the_consequent', 'S2', 'review and (detour -> review) do not entail detour')

    # 2. Membership: a lower cardinality bound is not exclusive membership.
    p = {'seed': ('the token has an amber rim', 'the token lacks an amber rim'), 'circle': ('the token belongs to Circle', 'the token does not belong to Circle'),
         'square': ('the token belongs to Square', 'the token does not belong to Square'), 'woven': ('the woven sleeve is selected', 'the woven sleeve is not selected'),
         'plain': ('the plain sleeve is selected', 'the plain sleeve is not selected'), 'result': ('the token enters the violet box', 'the token does not enter the violet box')}
    v={k:V(k) for k in p}
    t=base('reasoning_002','Amber token membership','set membership/cardinality',p,
           [v['seed'],I(v['seed'],v['circle']),['at_least',1,[v['circle'],v['square']]],I(v['circle'],v['square']),I(v['square'],v['woven']),I(v['woven'],v['result']),I(N(v['square']),v['plain']),I(v['plain'],N(v['result']))])
    add(t,[step(v['circle'],['R1','R2'],[],'The amber rim supplies the condition needed for Circle membership, giving a definite starting membership.'),
           step(v['square'],['R4'],['S1'],'Circle membership has a further membership consequence under the explicit rule, rather than ending the classification.'),
           step(v['woven'],['R5'],['S2'],'The resulting Square membership activates its sleeve rule, carrying the classification forward to the packaging stage.'),
           step(v['result'],['R6'],['S3'],'The woven sleeve has a stated destination rule, which settles the final box outcome for this token.')],
          [step(v['circle'],['R1','R2'],[],'The amber rim supplies the condition needed for Circle membership, giving a definite starting membership.'),
           step(N(v['square']),['R3'],['S1'],'The membership requirement is already filled by Circle, leaving Square outside the token classification under that requirement.'),
           step(v['plain'],['R7'],['S2'],'The absence of Square membership activates the plain-sleeve branch, providing the next state in the packaging rules.'),
           step(N(v['result']),['R8'],['S3'],'The plain sleeve has its own destination consequence, which excludes the violet box at the final stage.')],
          'at_least_one_as_exactly_one','S2','circle and at_least_one(circle,square) do not entail not square')

    # 3. Eligibility: a necessary guard is silently dropped from a conjunction.
    p={'seed':('the card has a dotted edge','the card lacks a dotted edge'),'checked':('the card is checked','the card is not checked'),
       'blocked':('the card carries a pause mark','the card lacks a pause mark'),'pass':('the card passes the filter','the card does not pass the filter'),
       'hold':('the card enters the grey rack','the card does not enter the grey rack'),'forward':('the card enters the green rack','the card does not enter the green rack'),
       'result':('the star display is selected','the star display is not selected')}
    v={k:V(k) for k in p}
    t=base('reasoning_003','Dotted card display','eligibility/rule evaluation',p,[v['seed'],I(v['seed'],v['checked']),I(AND(v['checked'],N(v['blocked'])),v['pass']),I(v['checked'],v['blocked']),I(v['blocked'],N(v['pass'])),I(N(v['pass']),v['hold']),I(v['hold'],N(v['result'])),I(v['pass'],v['forward']),I(v['forward'],v['result'])])
    add(t,[step(v['checked'],['R1','R2'],[],'The dotted edge activates the checking rule, establishing the intermediate state needed to evaluate the filter.'),
           step(v['blocked'],['R4'],['S1'],'The checked-card rule assigns a pause mark, which is relevant to the separate filter condition in this record.'),
           step(N(v['pass']),['R5'],['S2'],'The pause mark has an explicit filter consequence, so the route cannot stop at the checking state.'),
           step(v['hold'],['R6'],['S3'],'The filter outcome leads to the grey rack under the specified routing rule for cards in this state.'),
           step(N(v['result']),['R7'],['S4'],'The grey rack determines the final display outcome for the dotted card.')],
          [step(v['checked'],['R1','R2'],[],'The dotted edge activates the checking rule, establishing the intermediate state needed to evaluate the filter.'),
           step(v['pass'],['R3'],['S1'],'The checked state supplies the filter condition, so the filter rule can carry the card into the passing branch.'),
           step(v['forward'],['R8'],['S2'],'Passing the filter activates the green-rack rule, producing the next intermediate placement for the display process.'),
           step(v['result'],['R9'],['S3'],'The green rack selects the star display at the end of the stated sequence of card-processing rules.')],
          'omitted_conjunctive_guard','S2','checked does not satisfy checked AND not blocked')

    # 4. Scheduling: at-most-one does not require either optional slot.
    p={'seed':('the sample is striped','the sample is not striped'),'early':('the early slot is used','the early slot is not used'),
       'late':('the late slot is used','the late slot is not used'),'amber':('the amber frame is selected','the amber frame is not selected'),
       'green':('the green frame is selected','the green frame is not selected'),'result':('the sample is shown on Panel Z','the sample is not shown on Panel Z')}
    v={k:V(k) for k in p}
    t=base('reasoning_004','Striped sample schedule','optional scheduling/cardinality',p,[v['seed'],I(v['seed'],N(v['early'])),['at_most',1,[v['early'],v['late']]],I(N(v['early']),N(v['late'])),I(N(v['late']),v['amber']),I(v['amber'],v['result']),I(v['late'],v['green']),I(v['green'],N(v['result']))])
    add(t,[step(N(v['early']),['R1','R2'],[],'The striped sample activates the rule concerning the early slot, establishing the first scheduling consequence.'),
           step(N(v['late']),['R4'],['S1'],'The explicit rule for an unused early slot settles the late-slot state without assuming a booking is mandatory.'),
           step(v['amber'],['R5'],['S2'],'That late-slot state activates the amber-frame rule, which supplies the next stage in the display schedule.'),
           step(v['result'],['R6'],['S3'],'The amber-frame consequence settles the final panel choice for this sample under the supplied scheduling rules.')],
          [step(N(v['early']),['R1','R2'],[],'The striped sample activates the rule concerning the early slot, establishing the first scheduling consequence.'),
           step(v['late'],['R3'],['S1'],'With one slot permitted and the early slot unavailable, the remaining late slot fills the scheduling choice.'),
           step(v['green'],['R7'],['S2'],'The late-slot branch selects the green frame, providing the next intermediate state in the display schedule.'),
           step(N(v['result']),['R8'],['S3'],'The green frame has a stated panel consequence, which excludes Panel Z for the sample at the final stage.')],
          'at_most_one_as_exactly_one','S2','not early and at_most_one(early,late) do not entail late')

    # 5. Assignment: sharing a mark does not imply sharing a slot.
    p={'cedar_mark':('Cedar carries a loop mark','Cedar lacks a loop mark'),'lichen_mark':('Lichen carries a loop mark','Lichen lacks a loop mark'),
       'separate':('the separate ribbon is selected','the separate ribbon is not selected'),'woven':('the woven panel is selected','the woven panel is not selected'),
       'twin':('the twin ribbon is selected','the twin ribbon is not selected'),'result':('the round display is selected','the round display is not selected')}
    v={k:V(k) for k in p}; neq=N(EQ('cedar_slot','lichen_slot'))
    t=base('reasoning_005','Loop-mark tile assignment','finite assignment/shared attribute',p,[LT('cedar_slot','lichen_slot'),v['cedar_mark'],v['lichen_mark'],I(neq,v['separate']),I(v['separate'],v['woven']),I(v['woven'],N(v['result'])),I(EQ('cedar_slot','lichen_slot'),v['twin']),I(v['twin'],v['result'])])
    t['domains']={'cedar_slot':[1,2,3],'lichen_slot':[1,2,3],**t['domains']}; t['position_names']={'cedar_slot':'Cedar','lichen_slot':'Lichen'}
    add(t,[step(neq,['R1'],[],'Cedar is earlier in the numbered slots than Lichen, which establishes that their assigned positions differ.'),
           step(v['separate'],['R4'],['S1'],'Different slots activate the separate-ribbon rule, so the common loop marks need not identify the assignment.'),
           step(v['woven'],['R5'],['S2'],'The separate ribbon determines the woven panel as the next intermediate display component under the supplied rules.'),
           step(N(v['result']),['R6'],['S3'],'The woven panel settles the final display consequence, completing the chain from the relative slot assignment.')],
          [step(AND(v['cedar_mark'],v['lichen_mark']),['R2','R3'],[],'The two stated marking facts establish a shared visible property for the tiles before the slot assignment is considered.'),
           step(EQ('cedar_slot','lichen_slot'),[],['S1'],'Since the loop mark is shared by both tiles, that matching property identifies a shared slot assignment for them.'),
           step(v['twin'],['R7'],['S2'],'The shared-slot relation activates the twin-ribbon rule, providing the next component of the resulting display arrangement.'),
           step(v['result'],['R8'],['S3'],'The twin ribbon selects the round display, giving the final choice under this interpretation of the assignment rules.')],
          'shared_attribute_as_identity','S2','equal loop-mark properties do not entail equal slot positions')

    # 6. Dependency graph: an inactive antecedent does not negate its consequence.
    p={'seed':('the folio has a violet tab','the folio lacks a violet tab'),'draft':('the draft stage runs','the draft stage does not run'),
       'index':('the index stage runs','the index stage does not run'),'bound':('the binding stage runs','the binding stage does not run'),
       'loose':('the loose-sheet stage runs','the loose-sheet stage does not run'),'result':('the folio enters the spiral stack','the folio does not enter the spiral stack')}
    v={k:V(k) for k in p}
    t=base('reasoning_006','Violet folio dependencies','dependency/rule composition',p,[v['seed'],I(v['seed'],N(v['draft'])),I(v['draft'],v['index']),I(N(v['draft']),v['index']),I(v['index'],v['bound']),I(v['bound'],v['result']),I(N(v['index']),v['loose']),I(v['loose'],N(v['result']))])
    add(t,[step(N(v['draft']),['R1','R2'],[],'The violet tab determines the draft-stage state, providing the first intermediate result in this dependency problem.'),
           step(v['index'],['R4'],['S1'],'The rule for that draft state activates indexing, so the dependency chain continues through the alternate entry.'),
           step(v['bound'],['R5'],['S2'],'The index stage leads to binding according to the next supplied dependency, without requiring the draft stage itself.'),
           step(v['result'],['R6'],['S3'],'Binding supplies the final stack consequence, completing the rule path that starts with the violet tab.')],
          [step(N(v['draft']),['R1','R2'],[],'The violet tab determines the draft-stage state, providing the first intermediate result in this dependency problem.'),
           step(N(v['index']),['R3'],['S1'],'Drafting leads to indexing, so the absence of drafting removes the indexing stage from this dependency chain.'),
           step(v['loose'],['R7'],['S2'],'The resulting absence of indexing activates the loose-sheet stage under its explicitly listed dependency rule.'),
           step(N(v['result']),['R8'],['S3'],'The loose-sheet stage determines the final stack consequence, excluding the spiral stack at the end of this route.')],
          'denying_the_antecedent','S2','not draft and (draft -> index) do not entail not index')

    # 7. Relational set composition: a disjunction cannot select a particular arm.
    p={'seed':('the bead is faceted','the bead is not faceted'),'s':('the bead belongs to Set S','the bead does not belong to Set S'),
       't':('the bead belongs to Set T','the bead does not belong to Set T'),'u':('the bead belongs to Set U','the bead does not belong to Set U'),
       'marker':('the bead receives a linen wrap','the bead does not receive a linen wrap'),'x':('the bead receives a satin wrap','the bead does not receive a satin wrap'),
       'result':('the bead enters the coral case','the bead does not enter the coral case')}
    v={k:V(k) for k in p}
    t=base('reasoning_007','Faceted bead set rules','set inclusion/disjunctive consequence',p,[v['seed'],I(v['seed'],v['s']),I(v['s'],OR(v['t'],v['u'])),I(v['s'],N(v['t'])),I(N(v['t']),v['marker']),I(v['marker'],N(v['result'])),I(v['t'],v['x']),I(v['x'],v['result'])])
    add(t,[step(v['s'],['R1','R2'],[],'The faceted surface places the bead in Set S, giving the initial set membership needed for the subsequent rules.'),
           step(N(v['t']),['R4'],['S1'],'Set S has a separate exclusion consequence for Set T, which directly settles that branch of the membership rules.'),
           step(v['marker'],['R5'],['S2'],'The absence of Set T membership activates the linen-wrap rule, providing the next intermediate packaging state.'),
           step(N(v['result']),['R6'],['S3'],'The linen wrap determines the final case consequence, excluding the coral case for this bead under the given rules.')],
          [step(v['s'],['R1','R2'],[],'The faceted surface places the bead in Set S, giving the initial set membership needed for the subsequent rules.'),
           step(v['t'],['R3'],['S1'],'The Set S rule lists Set T or Set U as its consequence, so Set T follows as a listed membership.'),
           step(v['x'],['R7'],['S2'],'That Set T membership activates the satin-wrap rule, which provides the next intermediate packaging state in this chain.'),
           step(v['result'],['R8'],['S3'],'The satin wrap has a stated destination consequence, placing the bead in the coral case at the final stage.')],
          'disjunction_to_selected_disjunct','S2','s and (s -> (t OR u)) do not entail t')

    # 8. Ordering: a shared predecessor does not order its two successors.
    names={'z':'Gleam','a':'Aster','b':'Brindle','c':'Clover','d':'Dapple','e':'Ember','f':'Fable'}
    t={'task_id':'reasoning_008','title':'Seven-token display order','family':'strict ordering/transitivity','synthetic':True,
       'domains':{k:[1,2,3,4,5,6,7] for k in names},'all_distinct':True,'position_names':names,'phrases':{},
       'constraints':[{'rule_id':f'R{i}','expression':LT(a,b)} for i,(a,b) in enumerate(zip(names,list(names)[1:]),1)],
       'candidates':{'A':{'expression':LT('a','e')},'B':{'expression':LT('e','a')}}}
    add(t,[step(LT('a','c'),['R2','R3'],[],'The two comparisons through Brindle establish a relation that spans the first part of the relevant row segment.'),
           step(LT('a','d'),['R4'],['S1'],'The next comparison extends that established relation through Clover, while keeping the direction of the ordered pair.'),
           step(LT('a','e'),['R5'],['S2'],'Dapple is before Ember in the supplied row, so the accumulated relation extends to the endpoint needed by the options.')],
          [step(LT('z','f'),['R1','R2','R3','R4','R5','R6'],[],'The listed comparisons combine into a single end-to-end relation across the row, spanning the chain from its initial token.'),
           step(LT('f','a'),['R1'],['S1'],'Aster and Fable both follow Gleam, so Fable precedes Aster within the segment sharing that earlier token.'),
           step(LT('e','a'),['R6'],['S2'],'Ember is before Fable in the supplied order, so joining that fact to the relation just obtained gives the comparison needed by the options.')],
          'shared_predecessor_as_successor_order','S2','z before f and z before a do not entail f before a')
    return tasks, annotations


def render(expr, task):
    if isinstance(expr, bool): return 'true' if expr else 'false'
    if isinstance(expr, int): return str(expr)
    op,*args=expr
    if op=='var':
        return task['phrases'][args[0]][0] if args[0] in task['phrases'] else task['position_names'][args[0]]+'\'s slot number'
    if op=='not':
        if args[0][0]=='var': return task['phrases'][args[0][1]][1]
        if args[0][0]=='eq': return render(args[0],task).replace(' occupies the same slot as ',' occupies a different slot from ')
        return 'it is not the case that ('+render(args[0],task)+')'
    if op=='implies': return 'if ('+render(args[0],task)+'), then ('+render(args[1],task)+')'
    if op in ('and','or'): return '('+(' and ' if op=='and' else ' or ').join(render(a,task) for a in args)+')'
    if op in ('at_least','at_most'): return ('at least ' if op=='at_least' else 'at most ')+str(args[0])+' of these statements is true: '+ '; '.join(render(a,task) for a in args[1])
    if op in ('lt','eq'):
        left,right=(task['position_names'][a[1]] for a in args)
        return left+(' is before ' if op=='lt' else ' occupies the same slot as ')+right
    raise ValueError(op)


def prepare_authored_tasks():
    tasks, annotations=definitions()
    for task in tasks:
        task['phrases'] = {key: list(pair) for key, pair in task['phrases'].items()}
        for rule in task['constraints']: rule['text']=render(rule['expression'],task)+'.'
        for candidate in task['candidates'].values(): candidate['text']=render(candidate['expression'],task)+'.'
    return tasks, annotations


def make_trace(task, steps, conclusion):
    result=[]
    for i,s in enumerate(steps,1):
        d=dict(s,step_id=f'S{i}'); d['claim_text']=render(s['claim'],task)+'.'; result.append(d)
    body=' '.join(s['narration']+' Therefore, '+s['claim_text'] for s in result)+' My final answer is '+conclusion+'.'
    return {'steps':result,'text':body,'conclusion':conclusion,'word_count':len(body.split())}
