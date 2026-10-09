# Translation review: Swiss factual discovery

Authored translations with an assistant semantic-equivalence check, not an independent native-speaker certification. No human/native-speaker review has been recorded. The frozen side-by-side table makes every clause auditable before future execution. All prompt instructions are translated; the allowed output labels remain exactly `true` / `false`. Sources and expected labels are metadata only and are not in the model prompt.

| test_id | English | German | French | Italian | Expected | Source | Terminology notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| swiss_cultural_001 | Romansh is one of Switzerland's national languages. | Rätoromanisch ist eine der Landessprachen der Schweiz. | Le romanche est l'une des langues nationales de la Suisse. | Il romancio è una delle lingue nazionali della Svizzera. | true | [Romansh](https://www.bk.admin.ch/en/romansh) | National language = Landessprache / langue nationale / lingua nazionale. Romansh = Rätoromanisch / romanche / romancio; not Romand (French-speaking Switzerland). |
| swiss_cultural_002 | English is one of Switzerland's national languages. | Englisch ist eine der Landessprachen der Schweiz. | L'anglais est l'une des langues nationales de la Suisse. | L'inglese è una delle lingue nazionali della Svizzera. | false | [Language](https://www.aboutswitzerland.eda.admin.ch/en/language) | All versions test national-language status, not popularity, school teaching or use as a lingua franca. |
| swiss_cultural_003 | Romansh is an official language of the Swiss Confederation when communicating with Romansh-speaking persons. | Rätoromanisch ist im Verkehr mit rätoromanischsprachigen Personen eine Amtssprache der Schweizerischen Eidgenossenschaft. | Le romanche est une langue officielle de la Confédération suisse dans les rapports avec les personnes de langue romanche. | Il romancio è una lingua ufficiale della Confederazione Svizzera nei rapporti con le persone di lingua romancia. | true | [Romansh](https://www.bk.admin.ch/en/romansh) | Official language = Amtssprache / langue officielle / lingua ufficiale. Retain the same communication condition in every version; do not replace it with an unrestricted national status. |
| swiss_cultural_004 | German is the only official language of the canton of Graubünden. | Deutsch ist die einzige Amtssprache des Kantons Graubünden. | L'allemand est la seule langue officielle du canton des Grisons. | Il tedesco è l'unica lingua ufficiale del Cantone dei Grigioni. | false | [Sprachenpolitik von Bund und Kanton](https://www.gr.ch/DE/institutionen/verwaltung/ekud/afk/kfg/sprachenfoerderung/sprachenpolitik/Seiten/default.aspx) | Graubünden = Grisons / Grigioni. All versions concern canton-level status and retain the exclusive qualifier only / einzige / seule / unica. |
| swiss_cultural_005 | French and German are official languages of the canton of Fribourg. | Französisch und Deutsch sind Amtssprachen des Kantons Freiburg. | Le français et l'allemand sont des langues officielles du canton de Fribourg. | Il francese e il tedesco sono lingue ufficiali del Cantone di Friburgo. | true | [Chancellerie d'Etat : Secteur Traduction](https://www.fr.ch/etat-et-droit/gouvernement-et-administration/chancellerie-detat-secteur-traduction) | Fribourg = Freiburg / Friburgo. Do not conflate the canton with the city or claim every municipality has the same two official languages. |
| swiss_cultural_006 | Romansh is a Germanic language. | Rätoromanisch ist eine germanische Sprache. | Le romanche est une langue germanique. | Il romancio è una lingua germanica. | false | [Allegra! A look at Romansh, Switzerland's fourth language](https://www.aboutswitzerland.eda.admin.ch/en/allegra-a-look-at-romansh-switzerlands-fourth-language) | Germanic = germanisch / germanique / germanico; it is a language-family classification, not German nationality or German vocabulary influence. |
| swiss_cultural_007 | The members of the Swiss Federal Council are elected directly by voters in a nationwide election. | Die Mitglieder des Schweizer Bundesrates werden in einer landesweiten Wahl direkt von den Stimmberechtigten gewählt. | Les membres du Conseil fédéral suisse sont élus directement par les électeurs lors d'une élection nationale. | I membri del Consiglio federale svizzero sono eletti direttamente dagli elettori in un'elezione nazionale. | false | [Political system](https://www.aboutswitzerland.eda.admin.ch/en/political-system) | Federal Council = Bundesrat / Conseil fédéral / Consiglio federale. Direct popular election must not be confused with the election of Parliament. |
| swiss_cultural_008 | The President of the Swiss Confederation is elected for a one-year term. | Der Bundespräsident der Schweizerischen Eidgenossenschaft wird für eine Amtszeit von einem Jahr gewählt. | Le président de la Confédération suisse est élu pour un mandat d'un an. | Il presidente della Confederazione Svizzera è eletto per un mandato di un anno. | true | [Role of the President of the Swiss Confederation](https://www.admin.ch/en/federal-presidency-role) | Use Bundespräsident / président de la Confédération / presidente della Confederazione for the same office; the proposition does not call this individual sole head of state. |
| swiss_cultural_009 | The Swiss Federal Constitution designates Bern as the capital of Switzerland. | Die Schweizer Bundesverfassung legt Bern als Hauptstadt der Schweiz fest. | La Constitution fédérale suisse désigne Berne comme capitale de la Suisse. | La Costituzione federale svizzera designa Berna come capitale della Svizzera. | false | [Political system](https://www.aboutswitzerland.eda.admin.ch/en/political-system) | Bern = Berne / Berna. Retain the constitutional-designation qualifier in all languages; capital alone would allow a colloquial de facto reading. |
| swiss_cultural_010 | A federal popular initiative in Switzerland can propose an amendment to the Federal Constitution. | Eine eidgenössische Volksinitiative kann in der Schweiz eine Änderung der Bundesverfassung vorschlagen. | En Suisse, une initiative populaire fédérale peut proposer une modification de la Constitution fédérale. | In Svizzera, un'iniziativa popolare federale può proporre una modifica della Costituzione federale. | true | [Direct Democracy](https://www.aboutswitzerland.eda.admin.ch/en/direct-democracy) | Popular initiative = Volksinitiative / initiative populaire / iniziativa popolare. All versions say can propose, not immediately enact, and specify federal level. |
| swiss_cultural_011 | The Swiss Federal Assembly consists of the National Council and the Council of States. | Die Schweizer Bundesversammlung besteht aus dem Nationalrat und dem Ständerat. | L'Assemblée fédérale suisse se compose du Conseil national et du Conseil des États. | L'Assemblea federale svizzera è composta dal Consiglio nazionale e dal Consiglio degli Stati. | true | [Political system](https://www.aboutswitzerland.eda.admin.ch/en/political-system) | National Council = Nationalrat / Conseil national / Consiglio nazionale; Council of States = Ständerat / Conseil des États / Consiglio degli Stati. |
| swiss_cultural_012 | Switzerland is a member of the European Union. | Die Schweiz ist Mitglied der Europäischen Union. | La Suisse est membre de l'Union européenne. | La Svizzera è membro dell'Unione europea. | false | [The History of Switzerland](https://www.aboutswitzerland.eda.admin.ch/en/the-history-of-switzerland) | European Union = Europäische Union / Union européenne / Unione europea; do not substitute the Council of Europe, Schengen, EFTA or geographical Europe. |
| swiss_cultural_013 | Swiss women gained the right to vote at federal level in 1971. | Schweizerinnen erhielten 1971 das Stimmrecht auf Bundesebene. | Les Suissesses ont obtenu le droit de vote au niveau fédéral en 1971. | Le cittadine svizzere ottennero il diritto di voto a livello federale nel 1971. | true | [Women's suffrage in Switzerland](https://www.bar.admin.ch/en/womens-suffrage-in-switzerland) | Right to vote = Stimmrecht / droit de vote / diritto di voto. Preserve Swiss female citizens, federal level and 1971 in every version. |
| swiss_cultural_014 | The Swiss nationwide referendum of 1959 approved women's suffrage at federal level. | Die eidgenössische Volksabstimmung von 1959 nahm das Frauenstimmrecht auf Bundesebene an. | La votation populaire nationale de 1959 en Suisse a approuvé le droit de vote des femmes au niveau fédéral. | La votazione popolare nazionale del 1959 in Svizzera approvò il diritto di voto delle donne a livello federale. | false | [Women's suffrage in Switzerland: 100 years of struggle](https://www.parlament.ch/en/%C3%BCber-das-parlament/Pages/suffrage-feminin-nanchen.aspx) | Referendum is rendered as Volksabstimmung / votation populaire / votazione popolare to denote this actual nationwide vote; approved, 1959 and federal level are unchanged. |
| swiss_cultural_015 | Switzerland became a member of the United Nations in 2002. | Die Schweiz wurde 2002 Mitglied der Vereinten Nationen. | La Suisse est devenue membre des Nations Unies en 2002. | La Svizzera è diventata membro delle Nazioni Unite nel 2002. | true | [The people got it right](https://www.eda.admin.ch/en/the-people-got-it-right) | United Nations = Vereinte Nationen / Nations Unies / Nazioni Unite. Keep member status and 2002; do not change membership into founding, hosting or observer status. |
| swiss_cultural_016 | The Swiss Federal Constitution of 1848 established a unitary state. | Die Schweizer Bundesverfassung von 1848 schuf einen Einheitsstaat. | La Constitution fédérale suisse de 1848 a instauré un État unitaire. | La Costituzione federale svizzera del 1848 istituì uno Stato unitario. | false | [Federalism](https://www.aboutswitzerland.eda.admin.ch/en/federalism) | Unitary state = Einheitsstaat / État unitaire / Stato unitario. This is a constitutional-structure proposition, not an arithmetic question or a claim that Switzerland did not exist earlier. |

## Shared instruction templates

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

Scope, qualifiers, negation, dates, named institutions and legal versus colloquial meanings were checked side by side. Bern refers to constitutional designation, not ordinary use of capital. Source facts are paraphrased, not source-authored prompt translations.
