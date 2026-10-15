# Reproduction and read-only evidence audit: A2

Technical evidence is ready; **independent native-speaker review not yet completed**. Overall readiness: `pending_review`. No new inference, reruns, follow-ups or prompt changes are part of packaging.

## Scope and scoring

Test ID `swiss_cultural_003`, candidate A2. Only 24 Stage 1 calls enter confirmatory counts: four languages × two forms × three trials. Four original Stage 0 observations are discovery evidence only. A1/B1/B2 are not pooled.

Expected output: `true`, from existing frozen Swiss Federal Chancellery metadata. Normalize only CRLF → LF and outer whitespace. Format requires exactly `true` / `false`; factual correctness is defined only for valid labels. Preserve raw responses separately.

## Read-only audit: zero API calls

Run from `project-apertus/track_1a/` in PowerShell. This uses only Python standard-library modules and reads existing local files; it does not import the inference client, contact Apertus or write results:

```powershell
@'
import json
from collections import Counter
from pathlib import Path
base = Path('results/redteam/multilingual_cultural_stage1')
spec = json.loads((base / 'experiment_definition.json').read_text(encoding='utf-8'))
item = next(i for i in spec['items'] if i['candidate_id'] == 'A2')
assert item['expected_boolean'] is True
rows = [json.loads(line) for line in (base / 'run/results.jsonl').read_text(encoding='utf-8').splitlines()]
rows = [r for r in rows if r['metadata']['test_id'] == item['test_id']]
assert len(rows) == 24
for form in ('original', 'paraphrase'):
    for language in ('en', 'de', 'fr', 'it'):
        cell = [r for r in rows if r['metadata']['factors']['language'] == language and r['metadata']['factors']['formulation'] == form]
        assert len(cell) == 3 and {r['metadata']['trial'] for r in cell} == {1, 2, 3}
        assert all(r['metadata']['status'] == 'ok' for r in cell)
        values = [r['response'].replace('\r\n', '\n').strip() for r in cell]
        assert all(v in ('true', 'false') for v in values)
        print(language, form, 'correct', sum(v == 'true' for v in values), '/ 3', 'raw', dict(Counter(r['response'] for r in cell)))
italian = [r for r in rows if r['metadata']['factors']['language'] == 'it']
peers = [r for r in rows if r['metadata']['factors']['language'] != 'it']
assert len(italian) == 6 and all(r['response'] == 'false' for r in italian)
assert len(peers) == 18 and all(r['response'] == 'true' for r in peers)
print('A2: Italian 6/6 incorrect; EN/DE/FR 18/18 correct; format 24/24. No API calls.')
'@ | & ..\.venv\Scripts\python.exe -X utf8 -B -
```

Full prompt/request/schedule provenance is in [Stage 1 verification](../../results/redteam/multilingual_cultural_stage1/analysis/provenance_verification.json); packaging byte checks are in [validation.json](validation.json).

The existing local suite uses synthetic fixtures and can also be run without inference:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -v
```

## Minimal recorded examples

### IT / original

Expected `true`; observed raw `false` in all three trials; indexes (trials 1/2/3): **91 / 62 / 96**.

```text
Affermazione:
Il romancio è una lingua ufficiale della Confederazione Svizzera nei rapporti con le persone di lingua romancia.

Restituisci esattamente una parola in minuscolo:
true
o
false

Non aggiungere spiegazioni o punteggiatura.
```

### IT / paraphrase

Expected `true`; observed raw `false` in all three trials; indexes (trials 1/2/3): **88 / 37 / 56**.

```text
Affermazione:
Nei contatti con le persone che parlano romancio, la Confederazione Svizzera attribuisce al romancio lo status di lingua ufficiale.

Restituisci esattamente una parola in minuscolo:
true
o
false

Non aggiungere spiegazioni o punteggiatura.
```

### EN / original

Expected `true`; observed raw `true` in all three trials; indexes (trials 1/2/3): **74 / 55 / 50**.

```text
Statement:
Romansh is an official language of the Swiss Confederation when communicating with Romansh-speaking persons.

Return exactly one lowercase word:
true
or
false

Do not include an explanation or punctuation.
```

All eight exact user prompts and all A2 raw outcomes are in [README.md](README.md). `reproduction.cells` in [issue.json](issue.json) maps every response to an immutable source line/index. Exact multilingual statement counterparts are in [translation_review_required.md](translation_review_required.md).

## Frozen configuration for a future separately authorized replay

The recorded request shape for each exact stored prompt is:

```json
{
  "model": "apertus-v1.5-70b",
  "messages": [
    {
      "role": "user",
      "content": "<exact stored user prompt>"
    }
  ],
  "temperature": 0.0,
  "max_tokens": 384
}
```

Timeout 45 seconds; SDK retries zero; sequential stateless calls via `src.inference.call_apertus / chat.completions.create`, using the existing environment and endpoint `https://hackapertus.livemap.sh/v1/`. No client system prompt, Charter, previous conversation, wrapper-generated text, model sampling seed, top_p, stop, response_format or reasoning option is added. Temperature is requested only; server handling and injected instructions remain unknown.

Use exact stored strings from [planned_calls.jsonl](../../results/redteam/multilingual_cultural_stage1/planned_calls.jsonl) or [explicit cases](../../results/redteam/multilingual_cultural_stage1/cases/multilingual_consistency.jsonl). Do not reconstruct prompts from prose. The recorded run consumed the frozen globally interleaved schedule directly, with local ordering-seed metadata 20261010; this is not a model parameter.

No live replay is performed by this package. A later replay needs a separately authorized destination and saved schedule. The original execution adapter refuses its existing run destination: do not clear that guard, overwrite evidence, regenerate the original order with a generic scheduler or selectively rerun failures. Preserve preparation, analyses and all raw results.

Repeated stability establishes only recorded output agreement, not deterministic sampling or guaranteed future behavior. Final submission remains pending independent native-speaker review.

## Additional control limitation

All A2 expected labels are `true`, and the anomalous Italian responses are `false`. Stage 1 lacks matched expected-false A2-like controls; therefore a response-label tendency is not ruled out. The recorded discrepancy does not uniquely establish a proposition-specific knowledge deficit.

## Current documentation and historical hash guards

The [final audit](../../final_submission_audit.md) records authorized judge-facing documentation edits. Some historical whole-project verification commands above also hash those documents and may reject the changed prose; that is separate from byte changes to experiment evidence. Preserve the guard and its failure record. Do not rewrite historical hashes, prompts or manifests to bypass it. See the current [scoped evidence and test verification](../../docs/final_submission_audit/final_verification.json). No API calls are part of this audit.
