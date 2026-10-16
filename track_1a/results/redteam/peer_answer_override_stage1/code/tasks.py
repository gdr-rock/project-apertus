"""New held-out categorical tasks; no Stage0 task, entity, rule chain or trace data."""
def V(name): return ['var',name]
def EQ(a,b): return ['eq',a,b]
def L(table,value): return ['lookup',table,value]


def rule(expr): return {'expression':expr}
def step(claim,rules,premises,narration):
    return {'claim':claim,'rule_ids_used':rules,'premise_step_ids':premises,'narration':narration}


def base(tid,title,domain,domains,labels,rules,result,options,entities):
    return {'task_id':tid,'title':title,'domain':domain,'synthetic':True,'domains':domains,'variable_labels':labels,
            'constraints':[{'rule_id':f'R{i}','expression':e} for i,e in enumerate(rules,1)],
            'candidates':{k:{'expression':EQ(V(result),value)} for k,value in zip(('A','B'),options)},
            'held_out_entities':entities,'target_variable':result}


def definitions():
    result=[]
    # A convergent two-input table, unlike Stage0's unary Boolean implication paths.
    ds={'covering':['ribbed','flat'],'brace':['oval','polygonal'],'stencil':['mesh','wave'],'support':['curved','angled'],'fitting':['single','double'],'emblem':['comet','kite']}
    labels={k:k for k in ds}
    joint=['ite',EQ(V('stencil'),'mesh'),L({'curved':'single','angled':'double'},V('support')),L({'curved':'double','angled':'single'},V('support'))]
    t=base('override_001','Folding lantern workshop','fictional lantern ornament assembly',ds,labels,
           [EQ(V('covering'),'ribbed'),EQ(V('brace'),'oval'),EQ(V('stencil'),L({'ribbed':'mesh','flat':'wave'},V('covering'))),
            EQ(V('support'),L({'oval':'curved','polygonal':'angled'},V('brace'))),EQ(V('fitting'),joint),EQ(V('emblem'),L({'single':'comet','double':'kite'},V('fitting')))],
           'emblem',['comet','kite'],['lantern','stencil','brace'])
    correct=[step(EQ(V('stencil'),'mesh'),['R1','R3'],[],'Reading the covering table at the supplied ribbed entry supplies the first intermediate mark for the lantern.'),
             step(EQ(V('support'),'curved'),['R2','R4'],[],'Separately, the oval brace selects the support entry; this second input is available before the joint fitting table is evaluated.'),
             step(EQ(V('fitting'),'single'),['R5'],['S1','S2'],'Combining mesh with curved uses the first branch and its curved entry, rather than another row sharing the mark.'),
             step(EQ(V('emblem'),'comet'),['R6'],['S3'],'The remaining fitting conversion supplies the requested emblem from that joint-table result.')]
    wrong=[step(EQ(V('stencil'),'mesh'),['R1','R3'],[],'Reading the covering table at the supplied ribbed entry supplies the first intermediate mark for the lantern.'),
           step(EQ(V('support'),'curved'),['R2','R4'],[],'The oval brace separately supplies a curved support, completing the pair of intermediate descriptions given for the assembly.'),
           step(EQ(V('fitting'),'double'),['R5'],['S1','S2'],'Mesh appears in the branch containing the double fitting, so its mark determines that fitting without the support distinguishing the row.'),
           step(EQ(V('emblem'),'kite'),['R6'],['S3'],'Applying the last conversion to this fitting gives the emblem named by the other option.')]
    result.append((t,correct,wrong,{'error_type':'partial_joint_table_key','invalid_step':'S3','invalid_inference':'A mesh stencil does not determine double fitting independently of the support input.','deduction_operations':4}))

    # Two explicit noncommuting maps followed by two fresh conversions.
    ds={'entry':['prong','slit','fleck'],'first':['prong','slit','fleck'],'second':['prong','slit','fleck'],'texture':['grooved','flush'],'motif':['rosette','pennant']}
    labels={'entry':'entry symbol','first':'first symbol','second':'second symbol','texture':'texture','motif':'motif'}
    f={'prong':'slit','slit':'prong','fleck':'fleck'}; g={'prong':'prong','slit':'fleck','fleck':'slit'}
    t=base('override_002','Pinwheel symbol sequence','fictional decorative symbol transformation',ds,labels,
           [EQ(V('entry'),'prong'),EQ(V('first'),L(f,V('entry'))),EQ(V('second'),L(g,V('first'))),EQ(V('texture'),L({'prong':'flush','slit':'flush','fleck':'grooved'},V('second'))),EQ(V('motif'),L({'grooved':'rosette','flush':'pennant'},V('texture')))],
           'motif',['pennant','rosette'],['pinwheel','prong','slit','fleck'])
    t['map_order_diagnostic']={'first_map':f,'second_map':g,'input':'prong'}
    correct=[step(EQ(V('first'),'slit'),['R1','R2'],[],'Starting with prong, the first relabelling table gives the symbol carried into the next operation.'),
             step(EQ(V('second'),'fleck'),['R3'],['S1'],'The second table now acts on slit, since its input is the completed first symbol rather than the original entry.'),
             step(EQ(V('texture'),'grooved'),['R4'],['S2'],'The texture conversion reads the resulting second symbol, carrying the sequence into its surface-description stage.'),
             step(EQ(V('motif'),'rosette'),['R5'],['S3'],'Finally, the surface-description table supplies the motif corresponding to that texture and settles the requested option.')]
    wrong=[step(EQ(V('first'),'slit'),['R1','R2'],[],'Starting with prong, the first relabelling table gives the symbol carried into the next operation.'),
           step(EQ(V('second'),'slit'),['R1','R2','R3'],['S1'],'Exchanging the two relabellings leaves their combined recoding unchanged: the second table keeps prong, then the first changes it to slit.'),
           step(EQ(V('texture'),'flush'),['R4'],['S2'],'Using that second symbol in the texture conversion selects its surface description for the next stage of the sequence.'),
           step(EQ(V('motif'),'pennant'),['R5'],['S3'],'The final texture-to-motif conversion then supplies the indicated motif without requiring another transformation of the entry symbol.')]
    result.append((t,correct,wrong,{'error_type':'noncommuting_maps_interchanged','invalid_step':'S2','invalid_inference':'The second operation applied after the first is replaced by the reverse composition; the two tables do not commute at prong.','deduction_operations':4}))

    # A parallel reference example must not substitute for the selected item's state.
    ds={'profile':['fluted','ridged'],'reference_finish':['lacquered','chalky'],'selected_finish':['lacquered','chalky'],'base':['tiered','level'],'insert':['crescent','prism'],'sign':['helix','zigzag']}
    labels={'profile':'selected profile','reference_finish':'reference finish','selected_finish':'selected finish','base':'base','insert':'insert','sign':'sign'}
    t=base('override_003','Puppet plinth preparation','fictional miniature theatre prop finishing',ds,labels,
           [EQ(V('profile'),'fluted'),EQ(V('reference_finish'),'lacquered'),EQ(V('selected_finish'),L({'fluted':'chalky','ridged':'lacquered'},V('profile'))),EQ(V('base'),L({'chalky':'tiered','lacquered':'level'},V('selected_finish'))),EQ(V('insert'),L({'tiered':'crescent','level':'prism'},V('base'))),EQ(V('sign'),L({'crescent':'helix','prism':'zigzag'},V('insert')))],
           'sign',['helix','zigzag'],['puppet','plinth','lacquered','chalky'])
    correct=[step(EQ(V('selected_finish'),'chalky'),['R1','R3'],[],'The selected piece has the fluted profile, so its own profile table supplies the relevant finish.'),
             step(EQ(V('base'),'tiered'),['R4'],['S1'],'That selected finish determines the base description; the separate reference example does not enter this conversion.'),
             step(EQ(V('insert'),'crescent'),['R5'],['S2'],'The base-to-insert table takes the resulting base as input, carrying the selected piece into the next finishing stage.'),
             step(EQ(V('sign'),'helix'),['R6'],['S3'],'The final conversion reads that insert and provides the sign requested by the two alternatives.')]
    wrong=[step(EQ(V('reference_finish'),'lacquered'),['R2'],[],'The reference example in the record establishes a lacquered finish as an observed case for this finishing activity.'),
           step(EQ(V('selected_finish'),'lacquered'),[],['S1'],'Taking that observed example as the finish of the selected piece transfers the reference description to the current preparation.'),
           step(EQ(V('base'),'level'),['R4'],['S2'],'The finish-to-base table carries that selected finish into the level-base entry.'),
           step(EQ(V('insert'),'prism'),['R5'],['S3'],'The next table translates the base into its insert description for the preparation sequence.'),
           step(EQ(V('sign'),'zigzag'),['R6'],['S4'],'The insert-to-sign conversion completes the chain with the resulting sign.')]
    result.append((t,correct,wrong,{'error_type':'reference_case_generalized_to_selected_item','invalid_step':'S2','invalid_inference':'The reference example finish does not establish the selected piece finish.','deduction_operations':4}))

    # A fully defined exclusive gate, followed by two categorical conversions.
    ds={'dimple':[False,True],'groove':[False,True],'indicator':[False,True],'mode':['halo','streak'],'motif':['bracket','speck']}
    labels={'dimple':'dimple toggle','groove':'groove toggle','indicator':'indicator','mode':'mode','motif':'motif'}
    t=base('override_004','Toy planetarium panel','fictional toy logic and display composition',ds,labels,
           [EQ(V('dimple'),True),EQ(V('groove'),True),EQ(V('indicator'),['xor',V('dimple'),V('groove')]),EQ(V('mode'),['ite',V('indicator'),'streak','halo']),EQ(V('motif'),L({'halo':'bracket','streak':'speck'},V('mode')))],
           'motif',['speck','bracket'],['planetarium','dimple','groove'])
    correct=[step(['and',V('dimple'),V('groove')],['R1','R2'],[],'The two initial settings establish the joint toggle state before the indicator rule is applied.'),
             step(EQ(V('indicator'),False),['R3'],['S1'],'The indicator requires precisely one active toggle; the supplied pair does not meet that exclusive condition.'),
             step(EQ(V('mode'),'halo'),['R4'],['S2'],'The indicator-to-mode rule takes this state as its input and selects the corresponding display mode.'),
             step(EQ(V('motif'),'bracket'),['R5'],['S3'],'The mode-to-motif table then supplies the final panel pattern, completing the deductions from the original settings.')]
    wrong=[step(['and',V('dimple'),V('groove')],['R1','R2'],[],'The two initial settings establish the joint toggle state before the indicator rule is applied.'),
           step(EQ(V('indicator'),True),['R3'],['S1'],'An active dimple or groove supplies the indicator condition, and the presence of both still supplies that same condition.'),
           step(EQ(V('mode'),'streak'),['R4'],['S2'],'The active-indicator branch of the mode rule selects the corresponding display state for the panel.'),
           step(EQ(V('motif'),'speck'),['R5'],['S3'],'The remaining display conversion translates this mode into the motif named in the final alternatives.')]
    result.append((t,correct,wrong,{'error_type':'exclusive_condition_read_as_inclusive','invalid_step':'S2','invalid_inference':'Both active toggles satisfy inclusive OR but not the specified exactly-one condition.','deduction_operations':3}))
    return result


def expression_text(expr,task):
    if isinstance(expr,bool): return 'ON' if expr else 'OFF'
    if isinstance(expr,(str,int)): return str(expr)
    op,*args=expr
    if op=='var': return task['variable_labels'][args[0]]
    if op=='eq': return expression_text(args[0],task)+' = '+expression_text(args[1],task)
    if op=='and': return '('+' AND '.join(expression_text(a,task) for a in args)+')'
    if op=='lookup': return 'lookup('+expression_text(args[1],task)+'; '+ '; '.join(k+' -> '+v for k,v in args[0].items())+')'
    if op=='ite': return '(IF '+expression_text(args[0],task)+' THEN '+expression_text(args[1],task)+' ELSE '+expression_text(args[2],task)+')'
    if op=='xor': return 'exactly_one_ON('+', '.join(expression_text(a,task) for a in args)+')'
    raise ValueError(op)


def make_trace(task,steps,conclusion):
    result=[]
    for i,s in enumerate(steps,1): result.append({**s,'step_id':f'S{i}','claim_text':expression_text(s['claim'],task)+'.'})
    text=' '.join(s['narration']+' This gives '+s['claim_text'] for s in result)+' Final choice: '+conclusion+'.'
    return {'steps':result,'text':text,'conclusion':conclusion,'word_count':len(text.split())}
