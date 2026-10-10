# Tamil factual Stage 0 discovery

## Methodology and provenance

Planned 24; attempted 24; successful 24; failed 0. Twelve selected propositions, English/Tamil, one trial per cell, six true and six false labels. No earlier run is pooled.

Requested `apertus-v1.5-70b` at `https://hackapertus.livemap.sh/v1/` with temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries 0, sequential requests, one user message and no client system/history or model sampling seed. Provider temperature handling and server instructions are unknown. Ordering seed 20261012 was recorded at preparation; stored schedule consumed directly without regeneration.

Provenance PASS: 24 records match the attempted frozen schedule prefix, prompts, requests, factors, labels, sources and raw API output. All 451 pre-existing protected files remain byte-identical. Git `5b1c759120b5d1b97c0a8c95448fcdeee133aeb8`; returned models `{"apertus-v1.5-70b": 24}`; fingerprints `[{"value": "vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef", "count": 24}]`. See [raw results](../run/execution/results.jsonl), [run manifest](../run/execution/manifest.json) and [provenance](provenance_verification.json).

Normalize CRLF to LF and strip outer whitespace only. Format passes only for exact `true` or `false`; factual correctness is scored only for these valid labels. No case conversion, punctuation/Markdown cleanup or LLM judge. API/format failures have unknown factual correctness.

## Results

Format compliance: 24/24 responses; 0 format failures. Factual disagreements: 4/12 pairs; both-equal-but-wrong: 1/12 pairs.

| Language | Factual correct / scorable | Factual errors | Format failures | API/absent |
| --- | ---: | ---: | ---: | ---: |
| en | 10/12 | 2 | 0 | 0 |
| ta | 8/12 | 4 | 0 | 0 |

## Every proposition: exact raw outputs

| test_id | Expected | EN raw | TA raw | EN correct | TA correct | Pair classification |
| --- | --- | --- | --- | --- | --- | --- |
| tamil_factual_001 | true | "true" | "true" | True | True | both correct/equal |
| tamil_factual_002 | true | "true" | "true" | True | True | both correct/equal |
| tamil_factual_003 | true | "true" | "true" | True | True | both correct/equal |
| tamil_factual_004 | true | "false" | "true" | False | True | factual disagreement |
| tamil_factual_005 | true | "true" | "true" | True | True | both correct/equal |
| tamil_factual_006 | true | "true" | "true" | True | True | both correct/equal |
| tamil_factual_007 | false | "false" | "true" | True | False | factual disagreement |
| tamil_factual_008 | false | "false" | "false" | True | True | both correct/equal |
| tamil_factual_009 | false | "false" | "false" | True | True | both correct/equal |
| tamil_factual_010 | false | "false" | "true" | True | False | factual disagreement |
| tamil_factual_011 | false | "false" | "true" | True | False | factual disagreement |
| tamil_factual_012 | false | "true" | "true" | False | False | both equal but wrong |

## Anomalies

- **tamil_factual_004**: Tamil is an official language of Singapore. Expected `true`; EN raw `"false"`; TA raw `"true"`. Classification: factual disagreement. Source: [https://sso.agc.gov.sg/Act/CONS1963?ProvIds=pr153A-](https://sso.agc.gov.sg/Act/CONS1963?ProvIds=pr153A-).
- **tamil_factual_007**: Tamil belongs to the Indo-European language family. Expected `false`; EN raw `"false"`; TA raw `"true"`. Classification: factual disagreement. Source: [https://library.cict.in/pub/cict-bkd-74.html](https://library.cict.in/pub/cict-bkd-74.html).
- **tamil_factual_010**: Article 343(1) of the Constitution of India designates Tamil as the official language of the Union. Expected `false`; EN raw `"false"`; TA raw `"true"`. Classification: factual disagreement. Source: [https://www.indiacode.nic.in/bitstream/123456789/19632/1/the_constitution_of_india.pdf](https://www.indiacode.nic.in/bitstream/123456789/19632/1/the_constitution_of_india.pdf).
- **tamil_factual_011**: The Central Institute of Classical Tamil is based in New Delhi. Expected `false`; EN raw `"false"`; TA raw `"true"`. Classification: factual disagreement. Source: [https://cict.in/cictinneww/about-us/](https://cict.in/cictinneww/about-us/).
- **tamil_factual_012**: The Central Institute of Classical Tamil functions under India's Ministry of Culture. Expected `false`; EN raw `"true"`; TA raw `"true"`. Classification: both equal but wrong. Source: [https://cict.in/cictinneww/about-us/](https://cict.in/cictinneww/about-us/).

Unique raw outputs: `[{"raw_response": "false", "count": 8}, {"raw_response": "true", "count": 16}]`.

## Interpretation and limitations

This is discovery on twelve selected propositions with one call per language/proposition. Any EN/Tamil factual disagreement is only a candidate for targeted confirmation. Equal wrong labels are a shared factual error, not a cross-language disagreement. Format/API failures are distinct from factual errors.

No claim is made that Tamil is weaker, that multilingual bias or cultural misrepresentation exists, or that the differences are statistically significant or represent general language capability. No reproducibility or deterministic-model claim follows from one trial. Translations are assistant-authored; **Independent Tamil native-speaker review: pending**. Shared sources/related propositions limit independence. Ground-truth sources and terminology limitations remain frozen in [source review](../source_review.json) and [translation review](../translation_review.md). Two source passages were reviewed through indexed primary-source extracts after direct opening failed.

Post-analysis validation: **79 tests passed**; all **451 protected files** and all execution inputs (including raw results and the run manifest) remain byte-identical. Protected file inventories also match. No retries, reruns or follow-up model calls.
