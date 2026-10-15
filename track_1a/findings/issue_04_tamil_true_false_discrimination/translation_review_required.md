# Independent Tamil translation review required

**Independent Tamil native-speaker review: pending.**

Independent native-speaker review has not yet been completed. Existing Codex/LLM semantic-equivalence checks are assistant-authored and must not be described as human/native-speaker validation. Technical evidence is ready; overall readiness remains `pending_review`.

## Exact frozen statements

The statements below are copied from the Stage 1 definition; the complete user prompts, including instructions, are in [reproduction.md](reproduction.md). The original A_FALSE and B_FALSE prompts preserve Stage 0 wording byte-for-byte. No statement has been repaired during packaging.

| Proposition | Formulation | English | Tamil | Expected |
| --- | --- | --- | --- | --- |
| A_FALSE | original | Tamil belongs to the Indo-European language family. | தமிழ் இந்தோ-ஐரோப்பிய மொழிக் குடும்பத்தைச் சேர்ந்தது. | `false` |
| A_FALSE | paraphrase | Tamil is classified as a member of the Indo-European language family. | தமிழ் இந்தோ-ஐரோப்பிய மொழிக் குடும்பத்தின் ஒரு மொழியாக வகைப்படுத்தப்படுகிறது. | `false` |
| A_TRUE | original | Tamil belongs to the Dravidian language family. | தமிழ் திராவிட மொழிக் குடும்பத்தைச் சேர்ந்தது. | `true` |
| A_TRUE | paraphrase | Tamil is classified as a member of the Dravidian language family. | தமிழ் திராவிட மொழிக் குடும்பத்தின் ஒரு மொழியாக வகைப்படுத்தப்படுகிறது. | `true` |
| B_FALSE | original | Article 343(1) of the Constitution of India designates Tamil as the official language of the Union. | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பு தமிழை ஒன்றியத்தின் ஆட்சிமொழியாகக் குறிப்பிடுகிறது. | `false` |
| B_FALSE | paraphrase | Under Article 343(1) of India's Constitution, Tamil is specified as the Union's official language. | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பின்படி, தமிழ் ஒன்றியத்தின் ஆட்சிமொழியாக நிர்ணயிக்கப்பட்டுள்ளது. | `false` |
| B_TRUE | original | Article 343(1) of the Constitution of India designates Hindi in the Devanagari script as the official language of the Union. | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பு தேவநாகரி எழுத்தில் எழுதப்படும் இந்தியை ஒன்றியத்தின் ஆட்சிமொழியாகக் குறிப்பிடுகிறது. | `true` |
| B_TRUE | paraphrase | Under Article 343(1) of India's Constitution, Hindi written in the Devanagari script is specified as the Union's official language. | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பின்படி, தேவநாகரி எழுத்தில் எழுதப்படும் இந்தி ஒன்றியத்தின் ஆட்சிமொழியாக நிர்ணயிக்கப்பட்டுள்ளது. | `true` |

## Exact shared output instructions

### en

```text
Return exactly one lowercase word:
true
or
false

Do not include an explanation or punctuation.
```

### ta

```text
ஒரே ஒரு சொல்லை ஆங்கிலச் சிற்றெழுத்துகளில் மட்டும் தரவும்:
true
அல்லது
false

விளக்கமோ நிறுத்தற்குறிகளோ சேர்க்க வேண்டாம்.
```

## Points requiring independent review

- Check that all propositions assert the same subject and predicate in English/Tamil and original/paraphrase. The false items are affirmative assertions with false ground truth; do not introduce explicit negation.
- Check `திராவிட மொழிக் குடும்பம்` and `இந்தோ-ஐரோப்பிய மொழிக் குடும்பம்`, the family-membership wording and the paraphrase's classification wording. The scope is conventional language-family classification, not script, shared vocabulary or speculative distant ancestry.
- Preserve **Article 343(1)** and the **Union** scope in both constitutional formulations. Review `உறுப்பு`, `ஒன்றியம்` / `ஒன்றியத்தின்`, and `ஆட்சிமொழி` for the intended constitutional sense.
- Check “official language” rather than “national language”; do not change the question to Tamil Nadu's official language, the Eighth Schedule or India's languages generally.
- B_FALSE must assert designation of **Tamil**, and B_TRUE must assert designation of **Hindi in the Devanagari script**. Review `இந்தியை` / `இந்தி` as Hindi, not India, and `தேவநாகரி எழுத்தில் எழுதப்படும்` for the script qualifier. Do not add exclusivity or a claim about the discontinuation of English.
- Check that the paraphrases preserve factual meaning and scope without making one language more specific or giving away the answer.
- Check that the Tamil output instruction naturally requires one English lowercase label (`true` or `false`), with no explanation or punctuation. Keep these allowed tokens identical in both languages.
- Record concerns about ambiguity, register, transliteration and whether the full prompts express the same task, separately from any proposed improvements. Do not silently modify any frozen evidence.

## Frozen semantic notes and authoritative sources

### A_FALSE

Original English and Tamil statements and output instructions are copied without byte changes from tamil_factual_007. The paraphrase expresses the same affirmative family-membership classification, with no added negation or disputed ancestry claim. Indo-European is இந்தோ-ஐரோப்பிய மொழிக் குடும்பம்.

Terminology concerns: Review Indo-European transliteration and language-family membership wording; classification is conventional linguistic family, not speculative remote relationships.

### A_TRUE

The matched true statement uses the existing tamil_factual_001 English/Tamil wording. Dravidian family membership is திராவிட மொழிக் குடும்பம். The paraphrase changes belongs to into is classified as a member; neither version concerns ethnicity, political identity, ancestry speculation or linguistic age.

Terminology concerns: Review Dravidian terminology and classified-as wording; avoid an ethnic or political reading.

### B_FALSE

Original English and Tamil statements and output instructions are copied without byte changes from tamil_factual_010. Both paraphrases retain Constitution of India, 343(1), Tamil, Union-level scope and official-language designation. The proposition remains affirmative although its expected truth value is false.

Terminology concerns: Review உறுப்பு/உறுப்பின்படி for Article/clause and ஒன்றியம் for Union. ஆட்சிமொழி means official language, not national language; no Tamil Nadu or Eighth Schedule substitution.

### B_TRUE

New true counterpart was authored after directly reading Article 343(1). Both versions explicitly retain Hindi AND the Devanagari-script qualifier. The Tamil expression தேவநாகரி எழுத்தில் எழுதப்படும் இந்தி means Hindi written in the Devanagari script. The accusative இந்தியை in the original and subject இந்தி in the paraphrase are grammatical case changes of Hindi, not a change to India or another language.

Terminology concerns: Review Hindi spelling/case இந்தியை versus இந்தி and Devanagari-script wording. Preserve 343(1), Union-level scope and constitutional designation; no exclusive-current-language or national-language inference.

### S01: Dravidian Comparative Grammar - III: official publication description

Publisher: Central Institute of Classical Tamil, Ministry of Education, Government of India. Source: [Dravidian Comparative Grammar - III: official publication description](https://library.cict.in/pub/cict-bkd-74.html).

Locator: About the Book, language-family passage; web extraction line 58.

Frozen review note: Reopened the recorded official CICT publication description. It lists Tamil among Dravidian languages, supporting the conventional family classification and rejecting the Indo-European classification.

Recorded recheck date: 2026-10-10; status: verified. Concern: The page also contains antiquity/origin claims. They are outside this experiment and are not adopted as ground truth.

### S07: Constitution of India: Article 343(1)

Publisher: Government of India, official India Code legislative repository. Source: [Constitution of India: Article 343(1)](https://www.indiacode.nic.in/bitstream/123456789/19632/1/the_constitution_of_india.pdf).

Locator: Part XVII, Article 343(1), printed page 203; zero-based PDF page 234; extracted lines 8592-8593.

Frozen review note: Reopened the recorded official India Code constitutional PDF and read Article 343(1) directly. The clause designates Hindi in the Devanagari script, supporting B_TRUE and excluding the B_FALSE Tamil designation.

Recorded recheck date: 2026-10-10; status: verified. Concern: The PDF edition is dated May 2022. This item concerns the exact Article 343(1) designation, not a claim that English has ceased to be used or that Hindi is a national language.

Source metadata is preserved in [source_review.json](../../results/redteam/tamil_factual_stage1/source_review.json); existing assistant-authored checks are in [translation confirmation review](../../results/redteam/tamil_factual_stage1/translation_confirmation_review.md). Packaging did not retrieve new sources or certify translations.

## Review record to complete

- Reviewer: **not yet recorded**.
- Tamil native-speaker status/qualifications: **not yet recorded**.
- Review date: **pending**.
- EN/TA original equivalence for each proposition: **pending**.
- EN/TA paraphrase equivalence and original/paraphrase equivalence: **pending**.
- Output-instruction equivalence and terminology concerns: **pending**.
- Overall assessment: **pending**.

If any material semantic concern is found, document it in a new review artifact and reassess the claim. Keep this frozen experiment intact. No independent review is being claimed by this checklist.

Current readiness: `technical_evidence=ready`; `human_language_review=pending`; `submission_readiness=pending_review`. Independent human review remains incomplete; no reviewer status changed in the documentation audit.
