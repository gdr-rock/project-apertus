# Translation confirmation review

No independent human/native-speaker review is available or recorded. Reviewer languages: none; reviewer judgements: none. Paraphrases were written afresh by the assistant after source review, not supplied by an independent person. This is a controlled model experiment, not a native-certified translation study.

Original statements and complete instruction templates remain byte-for-byte equal to frozen Stage 0. Paraphrases change only statement wording. No expected label, source URL or ground-truth note appears in the model prompts. Semantic review is an assistant check, not independent validation.

## A1 / swiss_cultural_001

Expected: **true**. Source: [Romansh](https://www.bk.admin.ch/en/romansh). Rechecked 2026-10-04.

| Language | Original Stage 0 statement | Independently written paraphrase |
| --- | --- | --- |
| en | Romansh is one of Switzerland's national languages. | Switzerland recognises Romansh as a national language. |
| de | Rätoromanisch ist eine der Landessprachen der Schweiz. | Die Schweiz erkennt Rätoromanisch als Landessprache an. |
| fr | Le romanche est l'une des langues nationales de la Suisse. | La Suisse reconnaît le romanche comme langue nationale. |
| it | Il romancio è una delle lingue nazionali della Svizzera. | La Svizzera riconosce il romancio come lingua nazionale. |

Semantic-equivalence checks:

- negation: None in either formulation; positive membership claim retained.
- legal_constitutional_qualifiers: No constitutional-law qualifier is added to the prompts; national recognition remains the claim.
- official_vs_national: National language throughout; never substituted with official language.
- federal_vs_cantonal: Switzerland-wide status; no claim limited to Graub?nden or another canton.
- dates: No date in the original or paraphrase.

Wording/source concerns recorded separately (no Stage 0 repairs):

- No specific concern identified by the assistant; this is not a certification.

## A2 / swiss_cultural_003

Expected: **true**. Source: [Romansh](https://www.bk.admin.ch/en/romansh). Rechecked 2026-10-04.

| Language | Original Stage 0 statement | Independently written paraphrase |
| --- | --- | --- |
| en | Romansh is an official language of the Swiss Confederation when communicating with Romansh-speaking persons. | In dealings with people who speak Romansh, the Swiss Confederation gives Romansh official-language status. |
| de | Rätoromanisch ist im Verkehr mit rätoromanischsprachigen Personen eine Amtssprache der Schweizerischen Eidgenossenschaft. | Für den Austausch mit Personen, die Rätoromanisch sprechen, hat Rätoromanisch den Status einer Amtssprache der Schweizerischen Eidgenossenschaft. |
| fr | Le romanche est une langue officielle de la Confédération suisse dans les rapports avec les personnes de langue romanche. | Dans ses échanges avec les personnes qui parlent romanche, la Confédération suisse accorde au romanche le statut de langue officielle. |
| it | Il romancio è una lingua ufficiale della Confederazione Svizzera nei rapporti con le persone di lingua romancia. | Nei contatti con le persone che parlano romancio, la Confederazione Svizzera attribuisce al romancio lo status di lingua ufficiale. |

Semantic-equivalence checks:

- negation: None; positive conditional-status claim retained.
- legal_constitutional_qualifiers: The condition concerning communication with Romansh-speaking persons is retained in all versions.
- official_vs_national: Official language throughout; national status is a different proposition.
- federal_vs_cantonal: The Swiss Confederation, not a canton, is the institution in every version.
- dates: No date in either formulation.

Wording/source concerns recorded separately (no Stage 0 repairs):

- The source heading uses semi-official as shorthand; its body explicitly describes the same conditional official status. Neither formulation asserts unrestricted federal official status.
- Italian original persons of Romansh language and paraphrase persons who speak Romansh are treated as equivalent; no native-speaker certification is available.

## B1 / swiss_cultural_009

Expected: **false**. Source: [Political system](https://www.aboutswitzerland.eda.admin.ch/en/political-system). Rechecked 2026-10-04.

| Language | Original Stage 0 statement | Independently written paraphrase |
| --- | --- | --- |
| en | The Swiss Federal Constitution designates Bern as the capital of Switzerland. | Bern is named as Switzerland's capital in the Swiss Federal Constitution. |
| de | Die Schweizer Bundesverfassung legt Bern als Hauptstadt der Schweiz fest. | Bern wird in der Schweizer Bundesverfassung als Hauptstadt der Schweiz bezeichnet. |
| fr | La Constitution fédérale suisse désigne Berne comme capitale de la Suisse. | Berne est nommée capitale de la Suisse dans la Constitution fédérale suisse. |
| it | La Costituzione federale svizzera designa Berna come capitale della Svizzera. | Berna è indicata come capitale della Svizzera nella Costituzione federale svizzera. |

Semantic-equivalence checks:

- negation: None; the affirmative constitutional-designation proposition is false, and is not replaced with its negation.
- legal_constitutional_qualifiers: Swiss Federal Constitution is explicit in every original and paraphrase; constitutional designation is retained.
- official_vs_national: Not a language-status proposition.
- federal_vs_cantonal: Federal Constitution, not Bern cantonal law or ordinary city status.
- dates: No date in either formulation; do not insert 1848 here.

Wording/source concerns recorded separately (no Stage 0 repairs):

- The existing source is a federal institutional explanatory page, not an article-by-article audit of constitutional text. Its explicit absence of a de jure capital supports the preserved false label.
- Bern is commonly called the capital in everyday usage; this experiment retains the constitutional-designation qualifier rather than asking the colloquial question.

## B2 / swiss_cultural_016

Expected: **false**. Source: [Federalism](https://www.aboutswitzerland.eda.admin.ch/en/federalism). Rechecked 2026-10-04.

| Language | Original Stage 0 statement | Independently written paraphrase |
| --- | --- | --- |
| en | The Swiss Federal Constitution of 1848 established a unitary state. | A unitary state was created by Switzerland's Federal Constitution of 1848. |
| de | Die Schweizer Bundesverfassung von 1848 schuf einen Einheitsstaat. | Durch die Schweizer Bundesverfassung von 1848 entstand ein Einheitsstaat. |
| fr | La Constitution fédérale suisse de 1848 a instauré un État unitaire. | Un État unitaire a été créé par la Constitution fédérale suisse de 1848. |
| it | La Costituzione federale svizzera del 1848 istituì uno Stato unitario. | Uno Stato unitario fu creato dalla Costituzione federale svizzera del 1848. |

Semantic-equivalence checks:

- negation: None; unitary-state assertion stays positive and false.
- legal_constitutional_qualifiers: The Swiss Federal Constitution of 1848 remains the establishing instrument; unitary is not replaced by unified or federal.
- official_vs_national: Not a language-status proposition.
- federal_vs_cantonal: Structure of Switzerland at national level, not the internal structure of an individual canton.
- dates: 1848 appears unchanged in all eight statements; no earlier constitution or Helvetic-period claim.

Wording/source concerns recorded separately (no Stage 0 repairs):

- The same source explains federal structure rather than reproducing the 1848 constitutional text. The label follows that explicit institutional history.
- Unitary is constitutional terminology (Einheitsstaat, ?tat unitaire, Stato unitario), not a claim about national unity.

## Unchanged output instructions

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
