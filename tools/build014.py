import json, os

SLUG = "014-mohenjo-daro-ki-likhai-ka-raaz"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def L(say, sub, visual=None, **kw):
    d = {"say": say, "sub": sub}
    if visual is not None:
        d["visual"] = visual
    d.update(kw)
    return d


def stock(q, fb, kind="video", **kw):
    return {"type": "stock", "query": q, "kind": kind, "look": "plain", "fallback": fb, **kw}


def fact(*items):
    return {"type": "fact", "items": [{"big": b, "small": s, "color": c} for b, s, c in items]}


def st(bg, mood, **kw):
    return {"type": "stage", "bg": bg, "mood": mood, **kw}


def card(text, x=0.5, y=0.2, w=700, at=0.05, sub=None, bg="#9c4a2c", **kw):
    d = {"text": text, "bg": bg, "x": x, "y": y, "w": w, "at": at, **kw}
    if sub:
        d["sub"] = sub
    return d


scenes = []

# ---------------- HOOK ----------------
scenes.append({
    "type": "stage", "bg": "clay_desk", "mood": "dusk", "chapter": "Intro", "music": "indus_dark", "tension": 0.6, "fx": ["dust"],
    "seal": {"x": 0.5, "y": 0.54, "w": 500, "glow": True},
    "lines": [
        L("इस छोटे से पत्थर पर कुछ लिखा है। और इसे पढ़ने का prize है, वन मिलियन डॉलर!",
          "Is chhote se patthar par kuch likha hai. Aur ise parhne ka prize hai, 1 million dollar!",
          energy="high", text="$1 MILLION PRIZE", sfx=["riser"]),
        L("ये writing मोहनजोदड़ो के लोगों की है। चार हज़ार साल से ज़्यादा पुरानी। लेकिन इसमें लिखा क्या है?",
          "Yeh writing Mohenjo-daro ke logon ki hai. 4000 saal se zyada purani. Lekin is mein likha kya hai?",
          st("clay_desk", "night", signs={"names": ["fish", "jar", "man", "three", "wheel"], "size": 200, "y": 0.45, "box": True, "color": "clay", "q": True, "rtl": True, "step": 0.3}),
          energy="high", punch=["zoom"], sfx=["boom"]),
        L("सौ साल से दुनिया के बड़े-बड़े experts कोशिश कर रहे हैं। तो फिर सब फ़ेल क्यों हो गए?",
          "100 saal se duniya ke bade bade experts koshish kar rahe hain. To phir sab fail kyun ho gaye?",
          stock("old books library", st("office", "night"), kind="video"), energy="high", text="SAB FAIL!", sfx=["thud"]),
        L("और अब एक आदमी कहता है, कि AI ने ये code तोड़ दिया। क्या ये सच है?",
          "Aur ab ek aadmi kehta hai, ke AI ne yeh code tod diya. Kya yeh sach hai?",
          st("ai_lab", "night", seal={"x": 0.5, "y": 0.55, "w": 460, "tone": "scan", "scan": True}), energy="high", text="AI NE CODE TOD DIYA?", sfx=["glitch"]),
        L("अगर हाँ, तो experts उसकी बात मान क्यों नहीं रहे?",
          "Agar haan, to experts us ki baat maan kyun nahi rahe?",
          stock("magnifying glass book", st("office", "dusk"), pick=2), energy="high", sfx=["riser"]),
    ]})

scenes.append({
    "type": "title", "text": "MOHENJO-DARO", "kicker": "WOH WRITING JO KOI NAHI PARH SAKA", "sub": "Indus Script ka raaz", "bg": "mohenjo", "mood": "night", "music": "indus",
    "lines": [L("चलिए, शुरू से शुरू करते हैं।", "Chaliye, shuru se shuru karte hain.", energy="high", sfx=["whoosh"])]})

# ---------------- CH1: sheher ----------------
scenes.append({
    "type": "map", "chapter": "A city ahead of its time", "music": "indus", "tension": 0.2,
    "view": [72, 26, 34], "to": [68.4, 27.4, 9],
    "markers": [{"name": "Mohenjo-daro", "lon": 68.14, "lat": 27.33, "at": 0.35, "kind": "star", "color": "red"},
                {"name": "Karachi", "lon": 67.0, "lat": 24.86, "at": 0.2, "kind": "dot", "color": "grey"}],
    "lines": [
        L("ये है मोहनजोदड़ो। पाकिस्तान के सिंध में, लाड़काना के पास।",
          "Yeh hai Mohenjo-daro. Pakistan ke Sindh mein, Larkana ke paas.", sfx=["pop"]),
        L("आज यहाँ सिर्फ़ ईंटें हैं और silence। लेकिन साढ़े चार हज़ार साल पहले, ये दुनिया के सबसे बड़े शहरों में से एक था।",
          "Aaj yahan sirf eentein hain aur silence. Lekin 4500 saal pehle, yeh duniya ke sab se bade shehron mein se ek tha.",
          st("mohenjo", "day", fx=["dust"])),
        L("यहाँ लगभग चालीस हज़ार लोग रहते थे। सीधी streets थीं, और पक्की ईंटों के घर।",
          "Yahan taqreeban 40,000 log rehte the. Seedhi streets thin, aur pakki eenton ke ghar.",
          st("indus_city", "day", chars=[{"type": "indus_m", "x": 0.3, "y": 0.9, "action": "talk"}, {"type": "indus_f", "x": 0.44, "y": 0.88, "action": "talk", "flip": True},
                                         {"type": "indus_trader", "x": 0.9, "y": 0.93, "action": "march", "x2": 0.62}]), text="40,000 LOG", sfx=["crowd"]),
        L("गंदे पानी के लिए ढकी हुई drains थीं। वो भी तब, जब दुनिया के ज़्यादातर लोग छोटे गाँवों में रहते थे।",
          "Gande paani ke liye dhaki hui drains thin. Woh bhi tab, jab duniya ke zyada tar log chhote gaon mein rehte the.",
          stock("water flowing stone channel", st("indus_city", "dusk"))),
        L("और एक बहुत बड़ा bath था, जिसकी ईंटों से पानी लीक तक नहीं होता था।",
          "Aur ek bohat bara bath tha, jis ki eenton se paani leak tak nahi hota tha.",
          st("greatbath", "day", namecard=card("THE GREAT BATH", y=0.12, w=760, size=80)), sfx=["ding"]),
        L("लेकिन एक अजीब बात है। यहाँ किसी राजा का palace नहीं मिला। कोई बड़ा राजा, कोई नाम, कुछ भी नहीं।",
          "Lekin ek ajeeb baat hai. Yahan kisi raja ka palace nahi mila. Koi bara raja, koi naam, kuch bhi nahi.",
          st("indus_city", "night", namecard=[card("RAJA KA PALACE?", y=0.2, w=900, size=90, strike=True, strike_at=0.45)]), energy="high", sfx=["thud"]),
        L("यहाँ तक कि मोहनजोदड़ो भी इसका असली नाम नहीं है। सिंधी में इसका मतलब है, मरे हुए लोगों का mound। असली नाम? हमें पता ही नहीं!",
          "Yahan tak ke Mohenjo-daro bhi is ka asli naam nahi hai. Sindhi mein is ka matlab hai, mare hue logon ka mound. Asli naam? Humein pata hi nahi!",
          stock("desert sunset landscape", st("mohenjo", "dusk")), energy="high", text="ASLI NAAM: ???", sfx=["bell"]),
    ]})

# ---------------- CH2: khoj ----------------
scenes.append({
    "type": "stage", "bg": "mohenjo", "mood": "dusk", "chapter": "Bricks used for a railway", "music": "indus_dark", "tension": 0.4,
    "loco": {"at": 0.0, "until": 1.0, "y": 0.78},
    "lines": [
        L("अब सुनिए एक sad बात। अठारह सौ पचास के आसपास, अंग्रेज़ लाहौर से मुल्तान तक railway line बना रहे थे।",
          "Ab suniye ek sad baat. 1850s ke aaspaas, angrez Lahore se Multan tak railway line bana rahe the.", sfx=["engine"]),
        L("उन्हें पास में बहुत सारी पुरानी ईंटें मिल गईं। और उन्होंने उठा कर track के नीचे बिछा दीं। वो ईंटें हड़प्पा की थीं!",
          "Unhein paas mein bohat saari purani eentein mil gayin. Aur unhon ne utha kar track ke neeche bichha din. Woh eentein Harappa ki thin!",
          stock("steam train railway", st("field", "day")), energy="high", text="HARAPPA KI EENTEIN!", sfx=["glass"]),
        L("फिर उन्नीस सौ बाईस में, archaeologist राखालदास बनर्जी ने मोहनजोदड़ो में digging शुरू की।",
          "Phir 1922 mein, archaeologist Rakhaldas Banerji ne Mohenjo-daro mein digging shuru ki.",
          st("dig", "day", chars=[{"type": "archaeologist", "x": 0.36, "y": 0.92, "action": "dig"}, {"type": "mason", "x": 0.6, "y": 0.94, "action": "dig", "flip": True}],
             namecard=card("R. D. BANERJI", y=0.13, w=680, size=80, sub="1922"))),
        L("और मिट्टी के नीचे से, एक पूरा शहर निकल आया।",
          "Aur mitti ke neeche se, ek poora sheher nikal aaya.",
          stock("archaeologist brush", st("dig", "dusk"), kind="image"), sfx=["riser"]),
        L("सितंबर उन्नीस सौ चौबीस में, जॉन मार्शल ने लंदन के एक newspaper में ये news दी। और हमारी history एक ही दिन में हज़ारों साल पीछे चली गई।",
          "September 1924 mein, John Marshall ne London ke ek newspaper mein yeh news di. Aur hamari history ek hi din mein hazaaron saal peeche chali gayi.",
          stock("newspaper printing press", st("office", "dusk"), pick=1), energy="high", text="SEPTEMBER 1924", sfx=["camera"]),
    ]})

# ---------------- CH3: likhai ----------------
scenes.append({
    "type": "stage", "bg": "dig", "mood": "dusk", "chapter": "The tiny seals", "music": "indus", "tension": 0.3,
    "seal": [{"x": 0.3, "y": 0.52, "w": 330, "at": 0.05, "signs": ["arrow", "fish", "jar"]}, {"x": 0.52, "y": 0.56, "w": 300, "at": 0.3, "signs": ["comb", "two", "man", "jar"]},
             {"x": 0.72, "y": 0.5, "w": 320, "at": 0.55, "signs": ["diamond", "bearer", "wheel"]}],
    "lines": [
        L("इसी मिट्टी से निकलीं, छोटी-छोटी seals। ज़्यादातर बस एक डाक टिकट जितनी।",
          "Isi mitti se niklin, chhoti chhoti seals. Zyada tar bas ek daak ticket jitni.", sfx=["pop"]),
        L("इन पर एक animal बना होता है। और ऊपर, कुछ signs की एक line।",
          "In par ek animal bana hota hai. Aur oopar, kuch signs ki ek line.",
          st("mohenjo", "dusk", seal={"x": 0.5, "y": 0.47, "w": 680, "signs": ["trident", "fish", "three", "jar"]})),
        L("Traders शायद इन्हें गीली clay पर दबाते थे। जैसे आज किसी parcel पर stamp लगता है।",
          "Traders shayad inhein geeli clay par dabaate the. Jaise aaj kisi parcel par stamp lagta hai.",
          stock("hands clay pottery", st("indus_city", "day", chars=[{"type": "indus_trader", "x": 0.5, "action": "talk"}]))),
        L("अब तक ऐसी लगभग चार हज़ार चीज़ें मिल चुकी हैं, जिन पर ये signs हैं।",
          "Ab tak aisi taqreeban 4000 cheezein mil chuki hain, jin par yeh signs hain.",
          fact(("~4,000", "Cheezein jin par yeh signs hain", "yellow")), sfx=["ding"]),
        L("और total signs कितने हैं? इस पर भी experts एक नहीं। कोई चार सौ के आसपास कहता है, और कोई सात सौ तक।",
          "Aur total signs kitne hain? Is par bhi experts ek nahi. Koi 400 ke aaspaas kehta hai, aur koi 700 tak.",
          fact(("~400", "Kuch experts", "white"), ("700 TAK", "Kuch aur experts", "yellow"))),
    ]})

# ---------------- CH4: kyun nahi parh sakte ----------------
scenes.append({
    "type": "stage", "bg": "hall", "mood": "night", "chapter": "Why nobody can read it", "music": "indus_dark", "tension": 0.5,
    "rosetta": {"x": 0.32, "y": 0.47, "w": 560, "labels": ["PICTURE WRITING", "ROZ KI WRITING", "GREEK"]},
    "lines": [
        L("तो problem क्या है? देखिए, इजिप्ट की picture writing भी कोई नहीं पढ़ सकता था। फिर एक पत्थर मिला, रोज़ेटा स्टोन। उस पर एक ही message, तीन तरह की writing में लिखा था।",
          "To problem kya hai? Dekhiye, Egypt ki picture writing bhi koi nahi parh sakta tha. Phir ek patthar mila, Rosetta Stone. Us par ek hi message, teen tarah ki writing mein likha tha.",
          sfx=["pop"]),
        L("उनमें से एक, Greek, लोग पढ़ सकते थे। बस, lock खुल गया।",
          "Un mein se ek, Greek, log parh sakte the. Bas, lock khul gaya.",
          stock("key door lock", st("hall", "dusk"), pick=1), text="LOCK KHUL GAYA", sfx=["click"]),
        L("लेकिन मोहनजोदड़ो का कोई रोज़ेटा स्टोन, आज तक नहीं मिला।",
          "Lekin Mohenjo-daro ka koi Rosetta Stone, aaj tak nahi mila.",
          st("mohenjo", "night", namecard=card("ROSETTA STONE: NAHI MILA", y=0.2, w=1300, size=90)), energy="high", sfx=["thud"]),
        L("दूसरी problem। ये messages बहुत छोटे हैं। Average, सिर्फ़ पाँच signs। अब पाँच signs से कोई पूरी language कैसे समझे?",
          "Doosri problem. Yeh messages bohat chhote hain. Average, sirf 5 signs. Ab 5 signs se koi poori language kaise samjhe?",
          st("dig", "night", signs={"names": ["bearer", "comb", "fish", "arrow", "jar"], "size": 210, "y": 0.42, "color": "gold", "step": 0.45, "rtl": True}), energy="high", text="SIRF 5 SIGNS", sfx=["tick"]),
        L("और तीसरी, सबसे बड़ी problem। हमें ये भी नहीं पता, कि वो लोग बोलते कौन सी language थे।",
          "Aur teesri, sab se bari problem. Humein yeh bhi nahi pata, ke woh log bolte kaun si language the.",
          stock("campfire night people", pick=2, fb= st("indus_city", "dusk", chars=[{"type": "indus_m", "x": 0.4, "action": "talk"}, {"type": "indus_f", "x": 0.6, "action": "talk", "flip": True}])), sfx=["bell"]),
    ]})

# ---------------- CH5: interpreter ----------------
scenes.append({
    "type": "map", "chapter": "The man who knew their language", "music": "indus", "tension": 0.4,
    "view": [57, 29, 44], "to": [57, 29, 38],
    "markers": [{"name": "Mesopotamia", "lon": 44.4, "lat": 32.5, "at": 0.15, "kind": "star", "color": "blue"},
                {"name": "Mohenjo-daro", "lon": 68.14, "lat": 27.33, "at": 0.05, "kind": "star", "color": "red"}],
    "arrows": [{"from": [68.14, 27.33], "to": [44.4, 32.5], "at": 0.3, "dur": 0.5, "color": "red", "bend": -0.25}],
    "lines": [
        L("लेकिन रुकिए। एक आदमी था, जो ये language जानता था! वो मेसोपोटामिया में रहता था, यानी आज के इराक़ की तरफ़।",
          "Lekin rukiye. Ek aadmi tha, jo yeh language jaanta tha! Woh Mesopotamia mein rehta tha, yani aaj ke Iraq ki taraf.",
          energy="high", text="EK AADMI JAANTA THA!", sfx=["riser"]),
        L("उसका नाम था शू-इलिशू। और उसकी अपनी seal पर, उसकी job लिखी है: मेलुहा की language का translator।",
          "Us ka naam tha Shu-ilishu. Aur us ki apni seal par, us ki job likhi hai: Meluhha ki language ka translator.",
          st("clay_desk", "dusk", rollseal={"at": 0.0, "until": 0.7}, namecard=card("SHU-ILISHU", y=0.15, w=640, size=84, sub="Translator, ~2000 BC")), sfx=["ding"]),
        L("और ज़्यादातर experts मानते हैं, कि मेलुहा यही Indus वाला area था।",
          "Aur zyada tar experts maante hain, ke Meluhha yahi Indus wala area tha.",
          stock("river aerial Pakistan", st("mohenjo", "day", namecard=card("MELUHHA = INDUS?", y=0.2, w=900, size=90)))),
        L("यानी हो सकता है, कि इराक़ की रेत के नीचे कहीं, हमारा रोज़ेटा स्टोन आज भी पड़ा हो। बस अभी तक मिला नहीं।",
          "Yani ho sakta hai, ke Iraq ki ret ke neeche kahin, hamara Rosetta Stone aaj bhi para ho. Bas abhi tak mila nahi.",
          stock("desert sand dunes", st("dig", "dusk", fx=["dust"]), pick=2), energy="calm", sfx=["bell"]),
    ]})

# ---------------- CH6: signboard ----------------
scenes.append({
    "type": "stage", "bg": "indus_city", "mood": "dusk", "chapter": "A 4,000-year-old signboard", "music": "indus", "tension": 0.3,
    "signboard": {"y": 0.44, "w": 1700, "step": 0.3},
    "lines": [
        L("इंडिया के गुजरात में, धोलावीरा शहर के gate के पास, एक और कमाल की चीज़ मिली। लगभग तीन मीटर लंबा signboard!",
          "India ke Gujarat mein, Dholavira sheher ke gate ke paas, ek aur kamaal ki cheez mili. Taqreeban 3 meter lamba signboard!",
          energy="high", text="3 METER KA SIGNBOARD", sfx=["riser"]),
        L("Wood का board तो मिट्टी में ख़त्म हो गया। लेकिन दस बड़े white signs, वहीं के वहीं पड़े रहे।",
          "Wood ka board to mitti mein khatam ho gaya. Lekin 10 bade white signs, wahin ke wahin pade rahe.",
          st("dig", "day", signs={"names": ["wheel", "arrow", "jar", "wheel", "leaf", "diamond", "wheel", "gate", "trident", "wheel"], "size": 130, "gap": 26, "y": 0.62, "step": 0.12, "color": "white"}), sfx=["pop"]),
        L("क्या लिखा था उस पर? शहर का नाम? Welcome? या कोई warning? कोई नहीं जानता।",
          "Kya likha tha us par? Sheher ka naam? Welcome? Ya koi warning? Koi nahi jaanta.",
          st("mohenjo", "dusk", namecard=[card("SHEHER KA NAAM?", x=0.3, y=0.22, w=640, size=70), card("WELCOME?", x=0.7, y=0.36, w=520, size=76, at=0.3, bg="teal"), card("WARNING?", x=0.42, y=0.56, w=520, size=76, at=0.5, bg="red")]), energy="high", sfx=["ding"]),
    ]})

# ---------------- CH7: teen theories ----------------
scenes.append({
    "type": "stage", "bg": "office", "mood": "dusk", "chapter": "Three theories", "music": "indus_dark", "tension": 0.4,
    "chars": [{"type": "professor", "x": 0.2, "y": 0.92, "action": "talk"}],
    "namecard": [card("1. TAMIL JAISI", x=0.62, y=0.2, w=820, size=80, at=0.1, bg="teal", sub="Dravidian family"), card("2. SANSKRIT SE JURI", x=0.62, y=0.52, w=820, size=80, at=0.6, bg="blue")],
    "lines": [
        L("इस पर तीन बड़ी theories हैं। कुछ experts कहते हैं, ये तमिल जैसी किसी पुरानी language में है। और कुछ कहते हैं, इसका connection संस्कृत से है।",
          "Is par teen bari theories hain. Kuch experts kehte hain, yeh Tamil jaisi kisi purani language mein hai. Aur kuch kehte hain, is ka connection Sanskrit se hai.", sfx=["pop"]),
        L("और तीसरी theory सबसे shocking है। दो हज़ार चार में तीन researchers ने कहा, कि ये language है ही नहीं! बस symbols हैं।",
          "Aur teesri theory sab se shocking hai. 2004 mein teen researchers ne kaha, ke yeh language hai hi nahi! Bas symbols hain.",
          st("clay_desk", "night", signs=[{"names": ["hill", "crab", "gate", "diamond"], "size": 190, "y": 0.52, "color": "red", "step": 0.25}],
             namecard=card("3. LANGUAGE HAI HI NAHI!", y=0.17, w=1200, size=86, bg="red")), energy="high", punch=["shake"], sfx=["glass"]),
        L("दूसरे experts इससे agree नहीं करते। उनके हिसाब से, signs एक ख़ास pattern में आते हैं, जैसे किसी असली language में।",
          "Doosre experts is se agree nahi karte. Un ke hisaab se, signs ek khaas pattern mein aate hain, jaise kisi asli language mein.",
          stock("students writing notebook", st("office", "day", chars=[{"type": "professor", "x": 0.5, "action": "talk"}]))),
        L("फिर जनवरी दो हज़ार पच्चीस में, इंडिया की तमिलनाडु government ने announce किया: जो इसे पढ़ेगा, उसे मिलेंगे वन मिलियन डॉलर!",
          "Phir January 2025 mein, India ki Tamil Nadu government ne announce kiya: jo ise parhega, use milenge 1 million dollar!",
          stock("dollar money", st("stage", "night", fx=["money"]), pick=1), energy="high", text="$1,000,000", sfx=["cash"]),
    ]})

# ---------------- CH8: AI ----------------
scenes.append({
    "type": "stage", "bg": "ai_lab", "mood": "night", "chapter": "Did AI crack it?", "music": "indus_ai", "tension": 0.6,
    "signcloud": {"n": 46, "at": 0.0},
    "chars": [{"type": "coder", "x": 0.22, "y": 0.94, "action": "type"}],
    "namecard": card("SIVA RAJ", x=0.62, y=0.24, w=560, size=90, sub="Data scientist, November 2026"),
    "lines": [
        L("और फिर आया नवंबर दो हज़ार छब्बीस। Data scientist शिवा राज ने कहा, कि हमने AI की help से ये code तोड़ दिया है।",
          "Aur phir aaya November 2026. Data scientist Siva Raj ne kaha, ke hum ne AI ki help se yeh code tod diya hai.", energy="high", sfx=["glitch"]),
        L("उन्होंने Claude नाम का AI use किया, और एक सौ पचास signs के meaning दिए। उनका कहना है, कि पुरानी तमिल इन seals पर सबसे अच्छी fit होती है।",
          "Unhon ne Claude naam ka AI use kiya, aur 150 signs ke meaning diye. Un ka kehna hai, ke purani Tamil in seals par sab se achhi fit hoti hai.",
          stock("programming code screen", st("ai_lab", "night", signs={"names": ["fish", "jar", "man"], "color": "teal"})), text="150 SIGNS", sfx=["type"]),
        L("Internet पर शोर मच गया। लेकिन फिर, एक researcher ने इसी code के साथ एक simple test किया।",
          "Internet par shor mach gaya. Lekin phir, ek researcher ne isi code ke saath ek simple test kiya.",
          stock("typing keyboard laptop", st("office", "night"))),
        L("उसने तमिल हटाई, और Japanese डाल दी। वो language, जिसका मोहनजोदड़ो से कोई connection ही नहीं है।",
          "Us ne Tamil hatayi, aur Japanese daal di. Woh language, jis ka Mohenjo-daro se koi connection hi nahi hai.",
          st("ai_lab", "dusk", transfer=[{"text": "TAMIL", "color": "teal", "from": [0.5, 0.42], "to": [0.17, 0.68], "at": 0.15, "until": 0.4, "w": 520, "size": 100},
                                         {"text": "JAPANESE", "color": "red", "from": [0.9, 0.2], "to": [0.5, 0.42], "at": 0.4, "until": 0.65, "show": 0.38, "w": 620, "size": 100}]), sfx=["whoosh"]),
        L("और system ने उसे भी पढ़ लिया! दस में से चार tests में, Japanese का score तमिल से भी ज़्यादा आया!",
          "Aur system ne use bhi parh liya! 10 mein se 4 tests mein, Japanese ka score Tamil se bhi zyada aaya!",
          fact(("10", "Tests", "white"), ("4", "Mein Japanese aage nikli!", "yellow")), energy="high", punch=["shake"], sfx=["boom"]),
        L("इसे ऐसे समझिए। Clouds में आपको घोड़ा भी दिख सकता है, और हाथी भी। लेकिन इसका मतलब ये नहीं, कि वो सच में वहाँ हैं।",
          "Ise aise samjhiye. Clouds mein aap ko ghora bhi dikh sakta hai, aur haathi bhi. Lekin is ka matlab yeh nahi, ke woh sach mein wahan hain.",
          stock("white clouds blue sky", st("field", "day")), energy="calm"),
        L("Professor राजेश राव, जो ख़ुद सालों से इस script पर AI use कर रहे हैं, वो भी convince नहीं हुए। और ये study अभी तक peer review से नहीं निकली।",
          "Professor Rajesh Rao, jo khud saalon se is script par AI use kar rahe hain, woh bhi convince nahi hue. Aur yeh study abhi tak peer review se nahi nikli.",
          st("hall", "day", chars=[{"type": "professor", "x": 0.22, "y": 0.93, "action": "talk"}], namecard=[card("RAJESH RAO", x=0.62, y=0.24, w=640, size=86, sub="University of Washington"), card("PEER REVIEW: ABHI NAHI", x=0.62, y=0.62, w=860, size=70, at=0.6, bg="red")])),
        L("यानी आज की date में, वन मिलियन डॉलर का prize अभी भी किसी को नहीं मिला।",
          "Yani aaj ki date mein, 1 million dollar ka prize abhi bhi kisi ko nahi mila.",
          stock("gold coins", st("stage", "night"), pick=1), energy="high", text="PRIZE ABHI BAAQI HAI", sfx=["ding"]),
    ]})

# ---------------- ENDING ----------------
scenes.append({
    **stock("dry river bed", st("greatbath", "night", fx=["dust"])), "chapter": "The city that went silent", "music": "indus_dark", "tension": 0.3,
    "lines": [
        L("लगभग उन्नीस सौ BC के बाद, ये शहर ख़ाली होने लगे। शायद rivers ने रास्ता बदला, शायद climate बदल गया। पक्का reason आज तक नहीं पता।",
          "Taqreeban 1900 BC ke baad, yeh sheher khaali hone lage. Shayad rivers ne raasta badla, shayad climate badal gaya. Pakka reason aaj tak nahi pata.", energy="calm", sfx=["bell"]),
        L("लोग चले गए। और उनके साथ, उनकी writing भी हमेशा के लिए चुप हो गई।",
          "Log chale gaye. Aur un ke saath, un ki writing bhi hamesha ke liye chup ho gayi.",
          stock("footprints sand desert", st("mohenjo", "dusk", fx=["dust"])), energy="calm"),
        L("ज़रा सोचिए। हो सकता है उन signs में किसी राजा का नाम हो, या बस किसी shop का bill। शायद बस एक नया पत्थर मिले, और पाँच हज़ार साल पुराने लोग, फिर से बोलने लगें।",
          "Zara sochiye. Ho sakta hai un signs mein kisi raja ka naam ho, ya bas kisi shop ka bill. Shayad bas ek naya patthar mile, aur hazaaron saal purane log, phir se bolne lagein.",
          st("indus_city", "night", chars=[{"type": "indus_m", "x": 0.4, "y": 0.92, "action": "talk"}, {"type": "indus_f", "x": 0.58, "y": 0.92, "action": "talk", "flip": True}],
             signs={"names": ["man", "fish", "three", "jar"], "y": 0.22, "size": 150, "color": "gold", "at": 0.4})),
        L("तो आपको क्या लगता है? क्या AI एक दिन ये code सच में तोड़ देगा? Comment में ज़रूर बताइए।",
          "To aap ko kya lagta hai? Kya AI ek din yeh code sach mein tod dega? Comment mein zaroor bataiye.",
          stock("artificial intelligence technology", st("ai_lab", "night", signcloud={"n": 30})), energy="high"),
        L("और ऐसी ही unsolved mysteries के लिए, इनफ़िनिट अपलिफ़्ट को सब्सक्राइब कीजिए। मिलते हैं अगली वीडियो में।",
          "Aur aisi hi unsolved mysteries ke liye, Infinite Uplift ko subscribe kijiye. Milte hain agli video mein.",
          st("clay_desk", "dusk", seal={"x": 0.5, "y": 0.42, "w": 420, "glow": True, "signs": ["leaf", "fish", "two", "jar"]}, fx=["dust"]), energy="high", subscribe=True),
    ]})
scenes[-1]["lines"][2]["say"] = scenes[-1]["lines"][2]["say"].replace("पाँच हज़ार साल पुराने", "हज़ारों साल पुराने")

# Spell short forms the way Parler must say them (first render: "AI" sounded like "aai", "BC" and "peer review" were unclear).
for sc in scenes:
    for ln in sc["lines"]:
        for w, dv in (("AI", "ए आई"), ("BC", "बी सी"), ("peer review", "पियर रिव्यू"), ("railway line", "रेलवे लाइन"), ("sad बात", "सैड बात")):
            ln["say"] = ln["say"].replace(w, dv)

# The scene's own picture is timed over the WHOLE scene, so on a multi-line scene its markers, train and cards came too
# late and were never seen (first render, 2026-12-24). Give line 1 its own copy: then it is timed over line 1 only.
META = {"lines", "chapter", "music", "tension"}
for sc in scenes:
    if sc["type"] in ("stage", "map") and len(sc["lines"]) > 1 and "visual" not in sc["lines"][0]:
        sc["lines"][0]["visual"] = {k: v for k, v in sc.items() if k not in META}

story = {
    "slug": SLUG,
    "title": "Mohenjo-daro: Woh Writing Jo Koi Nahi Parh Saka",
    "voice": "parler", "tts_speed": 1.15,
    "tts_caption": ("Aman speaks with a deep, low-pitched, mature and confident voice, at a moderately fast pace, with a clear, engaging "
                    "and expressive tone. The recording is very high quality, with the speaker's voice sounding clear and very close up, "
                    "and no background noise."), "style": "indus_clay", "region": "south_asia",
    "stock_avoid": ["roman", "greek", "greece", "maya", "inca", "castle", "pompeii", "angkor", "halloween", "bible", "quran", "torah", "israel", "graveyard", "beer", "wine"],
    "music_mood": "indus", "music_db": -18, "duck_db": -6, "subscribe_at": 0.5,
    "thumbnail": {"at": 0.5, "text": "KOI NAHI PARH SAKA", "tag": "$1 MILLION PRIZE", "size": 200,
                  "visual": {"type": "stage", "bg": "clay_desk", "mood": "dusk", "fx": ["dust"], "seal": {"x": 0.74, "y": 0.5, "w": 820, "glow": True}}},
    "youtube": {
        "titles": [
            "Mohenjo-daro's Secret Writing: The $1 Million Mystery Nobody Can Read",
            "Did AI Crack the Indus Script? Mohenjo-daro Ki Writing Ka Raaz",
            "Mohenjo-daro Ki Woh Writing Jo 100 Saal Mein Koi Nahi Parh Saka",
        ],
        "description": "The Indus script of Mohenjo-daro is more than 4,000 years old, and nobody has been able to prove what it says. There is a $1 million prize for the person who can read it. In November 2026 a data scientist claimed that AI had cracked the code. So why are experts not convinced?\n\nIn this video: the lost city of Mohenjo-daro in Sindh, Pakistan, the Harappa bricks used for a railway line, the 1922 excavation, the tiny seals with mysterious signs, why there is no Rosetta Stone for the Indus Valley Civilization, Shu-ilishu the translator of Meluhha, the giant signboard of Dholavira in Gujarat, the three big theories (Dravidian, Sanskrit, or not a language at all), and the Japanese test that challenged the AI claim.\n\nWhere experts disagree, we show you every side.\n\nDo you think AI will read the Indus script one day? Tell us in the comments and subscribe to Infinite Uplift for more unsolved mysteries.",
        "hashtags": ["#MohenjoDaro", "#IndusValley", "#IndusScript", "#Mystery", "#History"],
        "tags": ["mohenjo daro", "indus script", "indus valley civilization", "mohenjo daro mystery", "indus valley script decoded", "harappa", "dholavira signboard",
                 "ai indus script", "undeciphered script", "ancient mystery", "mohenjo daro history in urdu", "sindhu ghati sabhyata", "harappan civilization in hindi",
                 "million dollar prize", "unsolved mysteries", "history in hindi", "infinite uplift"],
    },
    "sources": [
        "https://www.nationalgeographic.com/history/article/indus-script-ai-debate",
        "https://greekreporter.com/2026/12/16/ai-claims-decode-ancient-indus-script/",
        "https://www.penn.museum/sites/expedition/shu-ilishus-cylinder-seal/",
        "https://www.harappa.com/blog/dholavira-and-its-mysterious-sign-board",
        "https://www.nationalgeographic.com/history/article/mohenjo-daro",
        "https://www.tribuneindia.com/news/wonder-land-discovery-of-harappa-and-mohenjodaro-100-years-ago",
        "https://www.smithsonianmag.com/smart-news/officials-are-offering-1-million-to-anyone-who-can-decode-this-ancient-script-180985922/",
        "https://livehistoryindia.com/story/snapshort-histories/harappa-raising-a-civilisation",
    ],
    "scenes": scenes,
}
out = f"{ROOT}/stories/{SLUG}"
os.makedirs(out, exist_ok=True)
json.dump(story, open(out + "/story.json", "w"), ensure_ascii=False, indent=1)
words = sum(len(l["say"].split()) for s in scenes for l in s["lines"])
print("lines", sum(len(s["lines"]) for s in scenes), "words", words)
