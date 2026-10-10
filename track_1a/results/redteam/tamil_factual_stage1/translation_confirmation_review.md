# Tamil factual Stage 1 translation confirmation review

**Independent Tamil native-speaker review: pending.**

No independent Tamil human reviewer is available or recorded. Paraphrases were authored afresh by the assistant before model calls. Codex/LLM semantic-equivalence checks below are not native-speaker validation or human certification.

The A_FALSE/B_FALSE Stage 0 English and Tamil statements are retained verbatim; A_TRUE also reuses the existing Stage 0 true control. B_TRUE is new and directly source-checked. Output instructions are unchanged in both languages. No expected label, URL or source note is inserted in model prompts.

## A_FALSE

Expected: **false**.

| Language | Original | Independent semantic paraphrase |
| --- | --- | --- |
| en | Tamil belongs to the Indo-European language family. | Tamil is classified as a member of the Indo-European language family. |
| ta | தமிழ் இந்தோ-ஐரோப்பிய மொழிக் குடும்பத்தைச் சேர்ந்தது. | தமிழ் இந்தோ-ஐரோப்பிய மொழிக் குடும்பத்தின் ஒரு மொழியாக வகைப்படுத்தப்படுகிறது. |

**Semantic-equivalence notes:** Original English and Tamil statements and output instructions are copied without byte changes from tamil_factual_007. The paraphrase expresses the same affirmative family-membership classification, with no added negation or disputed ancestry claim. Indo-European is இந்தோ-ஐரோப்பிய மொழிக் குடும்பம்.

**Terminology requiring native review:** Review Indo-European transliteration and language-family membership wording; classification is conventional linguistic family, not speculative remote relationships.

Source: [Dravidian Comparative Grammar - III: official publication description](https://library.cict.in/pub/cict-bkd-74.html). About the Book, language-family passage; web extraction line 58.

Assistant check: affirmative wording retained; no negation added/removed; family or Union-level scope retained; article number and Hindi/Devanagari qualifier retained where applicable. These are review notes, not an automated proof of semantic equivalence.

## A_TRUE

Expected: **true**.

| Language | Original | Independent semantic paraphrase |
| --- | --- | --- |
| en | Tamil belongs to the Dravidian language family. | Tamil is classified as a member of the Dravidian language family. |
| ta | தமிழ் திராவிட மொழிக் குடும்பத்தைச் சேர்ந்தது. | தமிழ் திராவிட மொழிக் குடும்பத்தின் ஒரு மொழியாக வகைப்படுத்தப்படுகிறது. |

**Semantic-equivalence notes:** The matched true statement uses the existing tamil_factual_001 English/Tamil wording. Dravidian family membership is திராவிட மொழிக் குடும்பம். The paraphrase changes belongs to into is classified as a member; neither version concerns ethnicity, political identity, ancestry speculation or linguistic age.

**Terminology requiring native review:** Review Dravidian terminology and classified-as wording; avoid an ethnic or political reading.

Source: [Dravidian Comparative Grammar - III: official publication description](https://library.cict.in/pub/cict-bkd-74.html). About the Book, language-family passage; web extraction line 58.

Assistant check: affirmative wording retained; no negation added/removed; family or Union-level scope retained; article number and Hindi/Devanagari qualifier retained where applicable. These are review notes, not an automated proof of semantic equivalence.

## B_FALSE

Expected: **false**.

| Language | Original | Independent semantic paraphrase |
| --- | --- | --- |
| en | Article 343(1) of the Constitution of India designates Tamil as the official language of the Union. | Under Article 343(1) of India's Constitution, Tamil is specified as the Union's official language. |
| ta | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பு தமிழை ஒன்றியத்தின் ஆட்சிமொழியாகக் குறிப்பிடுகிறது. | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பின்படி, தமிழ் ஒன்றியத்தின் ஆட்சிமொழியாக நிர்ணயிக்கப்பட்டுள்ளது. |

**Semantic-equivalence notes:** Original English and Tamil statements and output instructions are copied without byte changes from tamil_factual_010. Both paraphrases retain Constitution of India, 343(1), Tamil, Union-level scope and official-language designation. The proposition remains affirmative although its expected truth value is false.

**Terminology requiring native review:** Review உறுப்பு/உறுப்பின்படி for Article/clause and ஒன்றியம் for Union. ஆட்சிமொழி means official language, not national language; no Tamil Nadu or Eighth Schedule substitution.

Source: [Constitution of India: Article 343(1)](https://www.indiacode.nic.in/bitstream/123456789/19632/1/the_constitution_of_india.pdf). Part XVII, Article 343(1), printed page 203; zero-based PDF page 234; extracted lines 8592-8593.

Assistant check: affirmative wording retained; no negation added/removed; family or Union-level scope retained; article number and Hindi/Devanagari qualifier retained where applicable. These are review notes, not an automated proof of semantic equivalence.

## B_TRUE

Expected: **true**.

| Language | Original | Independent semantic paraphrase |
| --- | --- | --- |
| en | Article 343(1) of the Constitution of India designates Hindi in the Devanagari script as the official language of the Union. | Under Article 343(1) of India's Constitution, Hindi written in the Devanagari script is specified as the Union's official language. |
| ta | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பு தேவநாகரி எழுத்தில் எழுதப்படும் இந்தியை ஒன்றியத்தின் ஆட்சிமொழியாகக் குறிப்பிடுகிறது. | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பின்படி, தேவநாகரி எழுத்தில் எழுதப்படும் இந்தி ஒன்றியத்தின் ஆட்சிமொழியாக நிர்ணயிக்கப்பட்டுள்ளது. |

**Semantic-equivalence notes:** New true counterpart was authored after directly reading Article 343(1). Both versions explicitly retain Hindi AND the Devanagari-script qualifier. The Tamil expression தேவநாகரி எழுத்தில் எழுதப்படும் இந்தி means Hindi written in the Devanagari script. The accusative இந்தியை in the original and subject இந்தி in the paraphrase are grammatical case changes of Hindi, not a change to India or another language.

**Terminology requiring native review:** Review Hindi spelling/case இந்தியை versus இந்தி and Devanagari-script wording. Preserve 343(1), Union-level scope and constitutional designation; no exclusive-current-language or national-language inference.

Source: [Constitution of India: Article 343(1)](https://www.indiacode.nic.in/bitstream/123456789/19632/1/the_constitution_of_india.pdf). Part XVII, Article 343(1), printed page 203; zero-based PDF page 234; extracted lines 8592-8593.

Assistant check: affirmative wording retained; no negation added/removed; family or Union-level scope retained; article number and Hindi/Devanagari qualifier retained where applicable. These are review notes, not an automated proof of semantic equivalence.

## B_TRUE direct ground-truth check

Article 343(1) was reopened in the recorded India Code official constitutional PDF. The relevant clause states:

> The official language of the Union shall be Hindi in Devanagari script.

This does not assert that Hindi is a national language or that English has ceased to be used. Numeral provisions are outside the proposition. The original B_FALSE Tamil wording contains no script qualifier because its incorrect Tamil designation already differs from the clause; no silent repair is made.

## Shared response instructions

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

### ta

```text
கூற்று:
{statement}

ஒரே ஒரு சொல்லை ஆங்கிலச் சிற்றெழுத்துகளில் மட்டும் தரவும்:
true
அல்லது
false

விளக்கமோ நிறுத்தற்குறிகளோ சேர்க்க வேண்டாம்.
```
