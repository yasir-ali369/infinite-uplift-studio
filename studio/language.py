"""Owner's language rule (repeated many times): modern everyday Hindi/Urdu + common ENGLISH words.
Whenever an easy English word exists, use the English word (written in Devanagari in `say`, English in `sub`).

`python -m studio.check` FAILS a story if a narration line (`say`) contains a word from HARD_WORDS.
Add every new word the owner points out here, with the English replacement."""
import re

# traditional/bookish word -> the modern English word people actually say
HARD_WORDS = {
    # numbers / science / measurement
    "दशमलव": "पॉइंट (23 पॉइंट 4)",
    "तापमान": "टेम्परेचर",
    "सेंटीग्रेड": "डिग्री सेल्सियस / डिग्री",
    "धरती": "अर्थ (Earth)",
    "पृथ्वी": "अर्थ (Earth)",
    "ज़मीन": "लैंड / ग्राउंड",
    "झुकाव": "टिल्ट",
    "झुकी": "टिल्टेड",
    "किरण": "सनलाइट / रे",
    "किरणें": "सनलाइट / रेज़",
    "सुरंग": "टनल",
    "टीला": "माउंड / छोटी पहाड़ी",
    "इमारत": "बिल्डिंग",
    "फ़ासला": "डिस्टेंस",
    "दूरी": "डिस्टेंस",
    "लम्हा": "मोमेंट",
    "लम्हे": "मोमेंट",
    "नतीजा": "रिज़ल्ट",
    "सबूत": "प्रूफ़",
    "इत्तेफ़ाक़": "कोइंसिडेंस",
    "मुताबिक़": "एकॉर्डिंग टू",
    "मौसम": "वेदर / सीज़न",
    "समंदर": "सी / ओशन",
    "सफ़र": "जर्नी",
    "दस्तरख़्वान": "टेबल",
    "रस्म": "ट्रेडिशन",
    "विरासत": "हेरिटेज",
    "ईसवी": "AD / CE",
    "मिस्र": "इजिप्ट",
    "शोध": "रिसर्च",
    "वैज्ञानिक": "साइंटिस्ट",
    "विज्ञान": "साइंस",
    "आविष्कार": "इन्वेंशन",
    "सदी": "सेंचुरी",
    "शताब्दी": "सेंचुरी",
    "दशक": "डिकेड",
    "प्रतिशत": "परसेंट",
    "फ़ीसद": "परसेंट",
    # directions
    "दक्षिण": "साउथ", "जुनूब": "साउथ", "उत्तर": "नॉर्थ", "शुमाल": "नॉर्थ",
    "पूर्व": "ईस्ट", "मशरिक़": "ईस्ट", "पश्चिम": "वेस्ट", "मग़रिब": "वेस्ट",
    # earlier owner examples
    "रिवायत": "स्टोरी / ट्रेडिशन", "मुख़ालिफ़त": "ऑपोज़िशन", "रज़ाकाराना": "वॉलंटियर", "ख़ानाजंगी": "सिविल वॉर",
    "मूजिद": "इन्वेंटर", "तारीख़दान": "हिस्टोरियन", "औसतन": "एवरेज", "पुरअसरार": "मिस्टीरियस",
    "ख़ुदमुख़्तार": "इंडिपेंडेंट", "मुनज़्ज़म": "ऑर्गनाइज़्ड", "तस्दीक़": "कन्फ़र्म", "संगठित": "ऑर्गनाइज़्ड",
    "घोषित": "अनाउंस", "सेना": "आर्मी", "सैनिक": "सोल्जर्स", "युद्ध": "वॉर", "राष्ट्रपति": "प्रेसिडेंट",
    "समझौता": "डील", "सीमा": "बॉर्डर", "इतिहास": "हिस्ट्री", "इतिहासकार": "हिस्टोरियन", "कविता": "पोएम",
    "प्रसिद्ध": "फ़ेमस", "गुप्त": "सीक्रेट", "रहस्य": "मिस्ट्री / सीक्रेट", "रहस्यमय": "मिस्टीरियस",
}
PHRASES = {
    "पत्थर के ज़माने": "स्टोन एज",
    "ख़ाना जंगी": "सिविल वॉर",
    "पुर-असरार": "मिस्टीरियस",
}

_NUKTA = "़"


def _norm(s):
    return s.replace(_NUKTA, "")


_HARD = {_norm(k): (k, v) for k, v in HARD_WORDS.items()}


def hard_words(say):
    """Returns [(word, replacement)] found in one Devanagari narration line."""
    found = []
    text = _norm(say)
    for ph, rep in PHRASES.items():
        if _norm(ph) in text:
            found.append((ph, rep))
    for tok in re.findall(r"[ऀ-ॿ]+", text):
        if tok in _HARD:
            found.append(_HARD[tok])
    return found
