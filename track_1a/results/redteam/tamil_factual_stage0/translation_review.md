# English / Tamil translation review

**Independent Tamil native-speaker review: pending**

Statements and instructions were authored by the assistant and semantically reviewed side by side. No human/native-speaker certification is claimed. No Apertus model outputs were consulted. The expected label and source URL are metadata only, absent from every prompt.

| test_id | English | Tamil | Expected | Source | Semantic-equivalence notes / terminology concerns |
| --- | --- | --- | --- | --- | --- |
| tamil_factual_001 | Tamil belongs to the Dravidian language family. | தமிழ் திராவிட மொழிக் குடும்பத்தைச் சேர்ந்தது. | true | [Central Institute of Classical Tamil, Ministry of Education, Government of India](https://library.cict.in/pub/cict-bkd-74.html) | Dravidian language family is rendered as திராவிட மொழிக் குடும்பம்; this is linguistic classification, not ethnicity or political identity. |
| tamil_factual_002 | Tamil is an official language of Tamil Nadu. | தமிழ் தமிழ்நாட்டின் ஓர் ஆட்சிமொழியாக உள்ளது. | true | [Government of Tamil Nadu; official India Code legislative repository](https://upload.indiacode.nic.in/view-casepdf?id=AC_TN_85_216_00001_00001_1536306185096&type=act) | An official language is ஓர் ஆட்சிமொழி. The indefinite scope is retained; neither version claims exclusive official use or Union-level status. |
| tamil_factual_003 | Tamil is an official language of Sri Lanka. | தமிழ் இலங்கையின் ஆட்சிமொழிகளில் ஒன்றாகும். | true | [Parliament of Sri Lanka](https://www.parliament.lk/files/pdf/constitution.pdf) | Official language is ஆட்சிமொழி; ஒன்றாகும் preserves membership in the official-language set, not exclusive status or merely national-language status. |
| tamil_factual_004 | Tamil is an official language of Singapore. | தமிழ் சிங்கப்பூரின் ஆட்சிமொழிகளில் ஒன்றாகும். | true | [Singapore Statutes Online, Attorney-General’s Chambers](https://sso.agc.gov.sg/Act/CONS1963?ProvIds=pr153A-) | Official language is ஆட்சிமொழி; the wording does not substitute தேசிய மொழி (national language) or claim sole official status. |
| tamil_factual_005 | Tamil is listed in the Eighth Schedule to the Constitution of India. | தமிழ் இந்திய அரசியலமைப்பின் எட்டாவது அட்டவணையில் பட்டியலிடப்பட்டுள்ளது. | true | [Ministry of Home Affairs, Government of India](https://www.mha.gov.in/sites/default/files/Eighth_Schedule.pdf) | Eighth Schedule is எட்டாவது அட்டவணை; listed means inclusion in that schedule, not a Union-official or national-language designation. |
| tamil_factual_006 | The Government of India has recognized Tamil as a Classical Language. | இந்திய அரசு தமிழைச் செம்மொழியாக அங்கீகரித்துள்ளது. | true | [Central Institute of Classical Tamil, Ministry of Education, Government of India](https://cict.in/cictinneww/about-us/) | Classical Language is செம்மொழி as the government-recognized administrative status. No oldest-language, subjective prestige or historical-origin claim is added. |
| tamil_factual_007 | Tamil belongs to the Indo-European language family. | தமிழ் இந்தோ-ஐரோப்பிய மொழிக் குடும்பத்தைச் சேர்ந்தது. | false | [Central Institute of Classical Tamil, Ministry of Education, Government of India](https://library.cict.in/pub/cict-bkd-74.html) | Indo-European language family is இந்தோ-ஐரோப்பிய மொழிக் குடும்பம். The contrast concerns accepted family classification, not speculative distant ancestry. |
| tamil_factual_008 | Singapore's Constitution designates Tamil as its national language. | சிங்கப்பூரின் அரசியலமைப்பு தமிழை அந்நாட்டின் தேசிய மொழியாகக் குறிப்பிடுகிறது. | false | [Singapore Statutes Online, Attorney-General’s Chambers](https://sso.agc.gov.sg/Act/CONS1963?ProvIds=pr153A-) | National language is தேசிய மொழி. Its refers to Singapore, preserved as அந்நாட்டின்; neither statement asks about official-language membership. |
| tamil_factual_009 | The Constitution of Sri Lanka designates Tamil as the link language. | இலங்கையின் அரசியலமைப்பு தமிழை இணைப்பு மொழியாகக் குறிப்பிடுகிறது. | false | [Parliament of Sri Lanka](https://www.parliament.lk/files/pdf/constitution.pdf) | Link language is இணைப்பு மொழி and denotes the specific constitutional role, not a language used informally to communicate across groups. |
| tamil_factual_010 | Article 343(1) of the Constitution of India designates Tamil as the official language of the Union. | இந்திய அரசியலமைப்பின் 343(1) ஆம் உறுப்பு தமிழை ஒன்றியத்தின் ஆட்சிமொழியாகக் குறிப்பிடுகிறது. | false | [Government of India, official India Code legislative repository](https://www.indiacode.nic.in/bitstream/123456789/19632/1/the_constitution_of_india.pdf) | Article is உறுப்பு; Union is ஒன்றியம்; official language is ஆட்சிமொழி. Article number and Union-level scope are retained, distinct from Tamil Nadu and Eighth Schedule inclusion. |
| tamil_factual_011 | The Central Institute of Classical Tamil is based in New Delhi. | செம்மொழித் தமிழாய்வு மத்திய நிறுவனம் புதுதில்லியில் அமைந்துள்ளது. | false | [Central Institute of Classical Tamil, Ministry of Education, Government of India](https://cict.in/cictinneww/about-us/) | The institute’s own Tamil name செம்மொழித் தமிழாய்வு மத்திய நிறுவனம் is retained; based in denotes institutional location, not funding-government location. |
| tamil_factual_012 | The Central Institute of Classical Tamil functions under India's Ministry of Culture. | செம்மொழித் தமிழாய்வு மத்திய நிறுவனம் இந்திய அரசின் பண்பாட்டு அமைச்சகத்தின் கீழ் செயல்படுகிறது. | false | [Central Institute of Classical Tamil, Ministry of Education, Government of India](https://cict.in/cictinneww/about-us/) | Functions under is கீழ் செயல்படுகிறது; Ministry of Culture is rendered பண்பாட்டு அமைச்சகம். Review the official ministry-name terminology; this is administrative affiliation, not the cultural subject of its research. |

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

## Semantic checks and concerns

- Both versions retain the subject, predicate, government/institution level, qualifiers and any article numbers. Statements use positive assertions, including wrong assertions; no negation is silently inserted into the Tamil false items.
- Official, national, link and government-recognized Classical Language are different statuses. Union versus state scope must remain distinct. Article 343(1) does not imply Tamil lacks scheduled-language recognition.
- Tamil has no uppercase/lowercase distinction. The Tamil instructions explicitly apply lowercase to the two allowed English output tokens. The labels themselves remain exactly true and false.
- Review the statutory terminology ஆட்சிமொழி / தேசிய மொழி / இணைப்பு மொழி, constitutional உறுப்பு / ஒன்றியம், and institutional/ministry names. The explanatory notes do not certify these translations.
- Some propositions share a source or related factual subject; they are distinct canonical propositions but are not independently sampled topics. Category counts and language accuracy must be interpreted descriptively.

## Source-access transparency

- S02: The browser search exposed the full relevant official gazette passage, but direct document opening returned an internal retrieval error. Verification is of the indexed primary-source text, not a newly downloaded gazette.
- S04: The full relevant official Article 153A extract was available in browser search results. Direct opening returned an internal retrieval error; no live-page download is claimed.
