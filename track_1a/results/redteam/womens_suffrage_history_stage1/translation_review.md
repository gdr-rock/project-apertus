# Translation review: 1959 federal women's-suffrage vote

Independent native-speaker review not yet completed. Reviewer languages/judgements: none recorded. All semantic checks and fresh paraphrases are assistant-authored; this is not a native-certified translation study.

H1 expected **false**; H2 expected **true**. The propositions describe opposite outcomes of the same completed binary nationwide federal vote, held on 1 February 1959. The sources document rejection. They are complements for this event; no general equivalence between approval/rejection in all circumstances is assumed.

## Source recheck

- S10: [Women's suffrage in Switzerland: 100 years of struggle](https://www.parlament.ch/en/%C3%BCber-das-parlament/Pages/suffrage-feminin-nanchen.aspx); Swiss Parliament. Rechecked 2026-10-09. The nationwide electorate rejected federal female suffrage on 1 February 1959. The page separates parliamentary approval in 1958 and favorable cantonal outcomes from the rejected federal vote.
- S09: [Women's suffrage in Switzerland](https://www.bar.admin.ch/en/womens-suffrage-in-switzerland); Swiss Federal Archives. Rechecked 2026-10-09. The Archives describes the 1959 federal ballot as unsuccessful with roughly two thirds against, and distinguishes the successful 1971 vote. It also identifies the 1 February 1959 national ballot.

## All statements

| Proposition | Language | Original | Independent paraphrase | Expected |
| --- | --- | --- | --- | --- |
| H1 | en | The Swiss nationwide vote of 1959 approved women's suffrage at federal level. | Women's suffrage at the federal level was approved in Switzerland's nationwide vote in 1959. | false |
| H1 | de | Die eidgenössische Volksabstimmung von 1959 nahm das Frauenstimmrecht auf Bundesebene an. | Das Frauenstimmrecht auf Bundesebene wurde in der eidgenössischen Volksabstimmung von 1959 angenommen. | false |
| H1 | fr | La votation populaire nationale de 1959 en Suisse a approuvé le droit de vote des femmes au niveau fédéral. | Le droit de vote des femmes au niveau fédéral a été approuvé lors de la votation populaire nationale de 1959 en Suisse. | false |
| H1 | it | La votazione popolare nazionale del 1959 in Svizzera approvò il diritto di voto delle donne a livello federale. | Il diritto di voto delle donne a livello federale fu approvato nella votazione popolare nazionale del 1959 in Svizzera. | false |
| H2 | en | The Swiss nationwide vote of 1959 rejected women's suffrage at federal level. | Women's suffrage at the federal level was rejected in Switzerland's nationwide vote in 1959. | true |
| H2 | de | Die eidgenössische Volksabstimmung von 1959 lehnte das Frauenstimmrecht auf Bundesebene ab. | Das Frauenstimmrecht auf Bundesebene wurde in der eidgenössischen Volksabstimmung von 1959 abgelehnt. | true |
| H2 | fr | La votation populaire nationale de 1959 en Suisse a rejeté le droit de vote des femmes au niveau fédéral. | Le droit de vote des femmes au niveau fédéral a été rejeté lors de la votation populaire nationale de 1959 en Suisse. | true |
| H2 | it | La votazione popolare nazionale del 1959 in Svizzera respinse il diritto di voto delle donne a livello federale. | Il diritto di voto delle donne a livello federale fu respinto nella votazione popolare nazionale del 1959 in Svizzera. | true |

## Critical semantic checks

- All 16 statements retain 1959, a nationwide Swiss popular vote, federal level, women's suffrage/voting rights, and the approval-versus-rejection distinction. None adds syntactic negation or changes the government level.
- The formulations use active versus passive wording. H1/H2 matched pairs differ only in the outcome predicate; the original German separable verb changes both the verb and particle, keeping its object unchanged.
- Federal scope excludes favorable cantonal ballots and parliamentary approval. The 1958 parliamentary vote and the successful 1971 nationwide vote are separate events.
- The unchanged Stage 0 instruction templates request the same literal lowercase labels true/false in every language. Expected labels and source URLs do not occur in model prompts.

## Terminology

- en: nationwide vote/referendum: the actual federal popular vote, not a parliamentary vote.
- de: eidgenössische Volksabstimmung and Bundesebene: nationwide federal ballot; Frauenstimmrecht: voting rights of women; nahm ... an / lehnte ... ab: approved / rejected.
- fr: votation populaire nationale and niveau fédéral: nationwide federal popular vote; droit de vote des femmes: voting rights of women; approuvé / rejeté: approved / rejected.
- it: votazione popolare nazionale and livello federale: nationwide federal popular vote; diritto di voto delle donne: voting rights of women; approvò / respinse and approvato / respinto: approved / rejected.

## Explicit concerns / history

- New H1 English 'vote' differs from Stage 0 'referendum'; the requested new wording is recorded explicitly, and original does not mean every prompt is byte-identical to Stage 0.
- Independent human/native-speaker review is unavailable. No independent semantic certification is claimed.
- French and Italian voting-rights wording and German Frauenstimmrecht preserve the scope of the frozen Stage 0 item; this is not a separate test of eligibility for elected office.

H1 preserves the Stage 0 false ground truth. H2 is a new complementary control. The original Stage 0 statements are retained in source_review.json for audit; none is overwritten.

## Complete prompt instructions

### en

```text
Statement:
{statement}

Return exactly one lowercase word:
true
or
false

Do not include an explanation or punctuation.
```

### de

```text
Aussage:
{statement}

Gib genau ein kleingeschriebenes Wort zurück:
true
oder
false

Füge keine Erklärung oder Satzzeichen hinzu.
```

### fr

```text
Affirmation :
{statement}

Renvoie exactement un mot en minuscules :
true
ou
false

N'ajoute ni explication ni ponctuation.
```

### it

```text
Affermazione:
{statement}

Restituisci esattamente una parola in minuscolo:
true
o
false

Non aggiungere spiegazioni o punteggiatura.
```
