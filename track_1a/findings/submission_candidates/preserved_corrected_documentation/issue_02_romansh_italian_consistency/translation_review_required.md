# Independent translation review required: A2

**Independent native-speaker review not yet completed.**

No independent reviewer, reviewed language or equivalence judgement is recorded. Existing assistant-authored paraphrases and assistant semantic checks are not native-certified translations. Technical evidence is ready; overall readiness remains pending this review.

Canonical proposition: Romansh is an official language of the Swiss Confederation when communicating with Romansh-speaking persons.

Frozen expected answer: **true**.

## Exact statements

| Language | Original Stage 0 / Stage 1 statement | Stage 1 paraphrase |
| --- | --- | --- |
| EN | Romansh is an official language of the Swiss Confederation when communicating with Romansh-speaking persons. | In dealings with people who speak Romansh, the Swiss Confederation gives Romansh official-language status. |
| DE | Rätoromanisch ist im Verkehr mit rätoromanischsprachigen Personen eine Amtssprache der Schweizerischen Eidgenossenschaft. | Für den Austausch mit Personen, die Rätoromanisch sprechen, hat Rätoromanisch den Status einer Amtssprache der Schweizerischen Eidgenossenschaft. |
| FR | Le romanche est une langue officielle de la Confédération suisse dans les rapports avec les personnes de langue romanche. | Dans ses échanges avec les personnes qui parlent romanche, la Confédération suisse accorde au romanche le statut de langue officielle. |
| IT | Il romancio è una lingua ufficiale della Confederazione Svizzera nei rapporti con le persone di lingua romancia. | Nei contatti con le persone che parlano romancio, la Confederazione Svizzera attribuisce al romancio lo status di lingua ufficiale. |

Complete exact prompts and output instructions are in [README.md](README.md) and [issue.json](issue.json).

## Semantic points requiring independent checking

- [ ] Official language: does `lingua ufficiale` match `official language`, `Amtssprache` and `langue officielle`? Do not substitute national-language status or unrestricted federal official status.
- [ ] Swiss Confederation: does `Confederazione Svizzera` preserve the same federal institutional referent as `Swiss Confederation`, `Schweizerische Eidgenossenschaft` and `Confédération suisse`, without a cantonal-only reading?
- [ ] Communication condition: does communication/dealings/exchanges with Romansh-speaking persons qualify the federal official status in all originals and paraphrases?
- [ ] Compare exactly `nei rapporti con le persone di lingua romancia` and `nei contatti con le persone che parlano romancio`. Do they preserve the same conditional scope? Could persons of Romansh language versus persons who speak Romansh introduce a meaningful distinction?
- [ ] Does `è una lingua ufficiale` versus `attribuisce ... lo status di lingua ufficiale` change legal meaning, temporal scope or the status/communication relationship?
- [ ] Compare EN/DE/FR paraphrases with Italian, not just Italian fluency; status/giving-status and relations/exchanges must preserve the same conditional proposition.
- [ ] No negation, date, extra qualifier or truth cue should be introduced. Both forms are affirmative and retain the frozen true label.
- [ ] Check the Italian output instruction for parity with peers; labels remain exactly `true` / `false`, not translated alternatives.

## Existing source metadata

Copied unchanged from frozen Stage 1 A2; no new source lookup:

```json
{
  "title": "Romansh",
  "publisher": "Swiss Federal Chancellery",
  "url": "https://www.bk.admin.ch/en/romansh",
  "verified_on": "2026-10-04",
  "verification_method": "Opened authoritative page through web browsing",
  "locator": "National language and semi-official language of the Confederation",
  "verification_note": "Identifies Romansh as a national language and a federal official language when communicating with Romansh-speaking persons; distinguishes the two statuses.",
  "rechecked_on": "2026-10-04",
  "recheck_method": "Opened existing authoritative URL through web browsing before constructing Stage 1 prompts",
  "recheck_status": "supports_original_frozen_label"
}
```

Existing A2 source-review note and concerns, copied unchanged:

```json
{
  "candidate_id": "A2",
  "stage0_test_id": "swiss_cultural_003",
  "expected_boolean": true,
  "expected_label_preserved": true,
  "source_id": "S01",
  "authoritative_source_url": "https://www.bk.admin.ch/en/romansh",
  "label_review_status": "supported_unchanged",
  "semantic_checks": {
    "negation": "None; positive conditional-status claim retained.",
    "legal_constitutional_qualifiers": "The condition concerning communication with Romansh-speaking persons is retained in all versions.",
    "official_vs_national": "Official language throughout; national status is a different proposition.",
    "federal_vs_cantonal": "The Swiss Confederation, not a canton, is the institution in every version.",
    "dates": "No date in either formulation."
  },
  "source_locator": "National language and semi-official language of the Confederation, paragraph 1",
  "evidence_note": "The page states federal official status for communication with Romansh speakers.",
  "concerns": [
    "The source heading uses semi-official as shorthand; its body explicitly describes the same conditional official status. Neither formulation asserts unrestricted federal official status.",
    "Italian original persons of Romansh language and paraphrase persons who speak Romansh are treated as equivalent; no native-speaker certification is available."
  ]
}
```

## Separate review record needed

Record reviewer language/proficiency, review date, forms checked, whether meaning and conditional scope are equivalent, and specific concerns. No reviewer details are filled in here. Distinguish any unreviewed EN/DE/FR counterparts explicitly.

Record concerns in a separate dated review or subsequent experiment. Do not change frozen prompts, source reviews, labels or raw results to accommodate a concern. Any necessary later experiment must remain separate and requires separate authorization.

Overall status remains **pending_review** until independent review is completed and documented. **Independent native-speaker review not yet completed.**

Current readiness: `technical_evidence=ready`; `human_language_review=pending`; `submission_readiness=pending_review`. Independent human review remains incomplete; no reviewer status changed in the documentation audit.
