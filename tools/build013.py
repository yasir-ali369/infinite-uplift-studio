import json, os

SLUG = "013-roopkund-skeleton-lake-ka-raaz"


def L(say, sub, visual=None, **kw):
    d = {"say": say, "sub": sub}
    if visual is not None:
        d["visual"] = visual
    d.update(kw)
    return d


def stock(q, fb, kind="video", **kw):
    d = {"type": "stock", "query": q, "kind": kind, "look": "plain", "fallback": fb}
    d.update(kw)
    return d


def fact(*items):
    return {"type": "fact", "items": [{"big": b, "small": s, "color": c} for b, s, c in items]}


def st(bg, mood, **kw):
    d = {"type": "stage", "bg": bg, "mood": mood}
    d.update(kw)
    return d


def card(text, x=0.5, y=0.2, w=700, at=0.05, sub=None, bg="blue", **kw):
    d = {"text": text, "bg": bg, "x": x, "y": y, "w": w, "at": at}
    if sub:
        d["sub"] = sub
    d.update(kw)
    return d


DNA_GROUPS = [{"label": "South Asian", "n": 23, "color": "orange"}, {"label": "Mediterranean", "n": 14, "color": "blue"},
              {"label": "Southeast Asian", "n": 1, "color": "green"}]
scenes = []

# ---------------- HOOK ----------------
scenes.append({
    "type": "stage", "bg": "roopkund", "mood": "dusk", "fx": ["fog"], "chapter": "Intro", "music": "frost_dark", "tension": 0.6,
    "bones": {"x": 0.5, "y": 0.86, "w": 0.7, "n": 24, "at": 0.0, "glow": True},
    "lines": [
        L("हिमालय में, पाँच हज़ार मीटर से ज़्यादा ऊँचाई पर, एक छोटी सी झील है। और उसके चारों तरफ़ पड़े हैं, सैकड़ों इंसानों के स्केलेटन्स।",
          "Himalaya mein, 5000 meter se zyada oonchai par, ek chhoti si jheel hai. Aur us ke charon taraf pade hain, saikdon insaano ke skeletons.",
          energy="high", text="SKELETON LAKE", sfx=["riser"]),
        L("ये लोग कौन थे? यहाँ इतनी ऊँचाई पर क्या कर रहे थे? और सब एक साथ कैसे मरे?",
          "Yeh log kaun the? Yahan itni oonchai par kya kar rahe the? Aur sab ek saath kaise mare?",
          st("roopkund", "night", ice={"at": 0.0, "until": 0.7}, bones={"x": 0.5, "y": 0.62, "w": 0.4, "n": 14, "at": 0.5, "seed": 3}),
          energy="high", text="KAUN THE YEH LOG?", punch=["zoom"], sfx=["boom"]),
        L("सालों तक जवाब था: एक ही तूफ़ान, एक ही रात।",
          "Saalon tak jawab tha: ek hi toofan, ek hi raat.",
          stock("hailstorm hail falling", st("himalaya", "storm", fx=["hail"])), sfx=["thunder"]),
        L("लेकिन फिर DNA टेस्ट हुआ, और पता चला कि इनमें से कुछ लोग, इंडिया के थे ही नहीं!",
          "Lekin phir DNA test hua, aur pata chala ke in mein se kuch log, India ke the hi nahi!",
          stock("DNA laboratory scientist", st("himalaya", "night", dna={"x": 0.5, "y": 0.5, "h": 0.8, "at": 0.0}))
          , energy="high", text="INDIA KE THE HI NAHI!", sfx=["glass"]),
        L("और सबसे अजीब बात? दोनों ग्रुप्स की मौत के बीच, लगभग एक हज़ार साल का फ़र्क़ है।",
          "Aur sab se ajeeb baat? Dono groups ki maut ke beech, taqreeban 1000 saal ka farq hai.",
          stock("snow mountain peaks clouds timelapse", st("himalaya", "dusk")), energy="high", text="1000 SAAL KA FARQ", sfx=["riser"]),
    ]})

scenes.append({
    "type": "title", "text": "ROOPKUND", "kicker": "SKELETON LAKE KA RAAZ", "sub": "Uttarakhand, Himalaya", "bg": "himalaya", "mood": "night", "music": "frost",
    "lines": [L("चलिए, इस झील तक चलते हैं।", "Chaliye, is jheel tak chalte hain.", energy="high", sfx=["whoosh"])]})

# ---------------- CH1: jheel ----------------
scenes.append({
    "type": "map", "chapter": "Yeh jheel hai kahan?", "music": "frost", "tension": 0.2,
    "view": [80, 24, 30], "to": [79.73, 30.26, 5],
    "markers": [{"name": "Roopkund", "lon": 79.73, "lat": 30.26, "at": 0.35, "kind": "star", "color": "red"},
                {"name": "Delhi", "lon": 77.21, "lat": 28.61, "at": 0.2, "kind": "dot", "color": "grey"}],
    "lines": [
        L("ये है रूपकुंड। इंडिया के उत्तराखंड में, चमोली डिस्ट्रिक्ट के पहाड़ों में।",
          "Yeh hai Roopkund. India ke Uttarakhand mein, Chamoli district ke pahaadon mein.", sfx=["pop"]),
        L("झील बहुत छोटी है, बस चालीस मीटर के आसपास। और साल के ज़्यादातर महीने, ये बर्फ़ से जमी रहती है।",
          "Jheel bohat chhoti hai, bas 40 meter ke aaspaas. Aur saal ke zyada tar mahine, yeh barf se jami rehti hai.",
          stock("frozen lake ice cracks", st("lakeshore", "day", ice={"at": 0.0, "until": 2.0, "band": [0.52, 0.74]}))),
        L("और गहराई? एवरेज बस तीन मीटर। यानी एक छोटा सा, जमा हुआ पानी का कटोरा।",
          "Aur gehrai? Average bas 3 meter. Yani ek chhota sa, jama hua paani ka katora.",
          st("lakeshore", "dusk", namecard=[card("~40 M", x=0.3, y=0.3, w=420, size=100, sub="Chaurai"), card("~3 M", x=0.7, y=0.3, w=420, size=100, at=0.4, sub="Gehrai", bg="grey")])),
        L("यहाँ पहुँचने के लिए, लोहाजंग से, कई दिनों का मुश्किल ट्रेक करना पड़ता है।",
          "Yahan pahunchne ke liye, Lohajung se, kai dinon ka mushkil trek karna padta hai.",
          stock("trekkers hiking snow mountain", st("himalaya", "day", chars=[{"type": "trekker", "x": 0.15, "action": "march", "x2": 0.4}]))),
        L("रास्ते में पहले बेदनी बुग्याल जैसे हरे घास के मैदान आते हैं, और फिर बस बर्फ़ और पत्थर।",
          "Raaste mein pehle Bedni Bugyal jaise hare ghaas ke maidan aate hain, aur phir bas barf aur patthar.",
          stock("Himalayan alpine meadow", st("himalaya", "dusk", fx=["fog"]))),
        L("और जब गर्मियों में बर्फ़ पिघलती है, तो पानी के नीचे और किनारों पर, हड्डियाँ दिखने लगती हैं।",
          "Aur jab garmiyon mein barf pighalti hai, to paani ke neeche aur kinaron par, haddiyan dikhne lagti hain.",
          st("lakeshore", "day", ice={"at": 0.05, "until": 0.6, "band": [0.52, 0.74]}, bones=[{"x": 0.5, "y": 0.64, "w": 0.6, "n": 12, "at": 0.45, "seed": 5},
                                                                      {"x": 0.5, "y": 0.88, "w": 0.8, "n": 14, "at": 0.6, "seed": 6}]),
          energy="calm", sfx=["bell"]),
        L("कितने लोग? कुछ रिपोर्ट्स तीन सौ से ज़्यादा कहती हैं, और कुछ, आठ सौ तक।",
          "Kitne log? Kuch reports 300 se zyada kehti hain, aur kuch, 800 tak.",
          fact(("300+", "Kuch reports", "white"), ("800 TAK", "Kuch reports", "yellow")), sfx=["ding"]),
    ]})

# ---------------- CH2: 1942 ----------------
scenes.append({
    "type": "stage", "bg": "himalaya", "mood": "dusk", "chapter": "1942: pehli khoj", "music": "frost_tension", "tension": 0.5,
    "chars": [{"type": "ranger", "x": 0.2, "action": "march", "x2": 0.36}],
    "namecard": card("HARI KISHAN MADHWAL", x=0.62, y=0.2, w=900, size=80, sub="Forest ranger"),
    "lines": [
        L("सन उन्नीस सौ बयालीस। एक फ़ॉरेस्ट रेंजर, हरि किशन मधवाल, पेट्रोल करते हुए यहाँ पहुँचे।",
          "San 1942. Ek forest ranger, Hari Kishan Madhwal, patrol karte hue yahan pahunche.", sfx=["pop"]),
        L("और उन्होंने देखा, झील के अंदर और आसपास, हर तरफ़ इंसानी हड्डियाँ।",
          "Aur unhon ne dekha, jheel ke andar aur aaspaas, har taraf insaani haddiyan.",
          st("lakeshore", "dusk", bones={"x": 0.5, "y": 0.87, "w": 0.85, "n": 26, "at": 0.0, "seed": 8},
             chars=[{"type": "ranger", "x": 0.12, "action": "shock"}]), energy="high", text="HAR TARAF HADDIYAN", sfx=["boom"]),
        L("उस वक़्त दूसरी वर्ल्ड वॉर चल रही थी। तो ब्रिटिश अफ़सर डर गए: कहीं ये जापानी सोल्जर्स तो नहीं, जो चुपके से इंडिया में घुस रहे थे?",
          "Us waqt doosri World War chal rahi thi. To British afsar dar gaye: kahin yeh Japanese soldiers to nahi, jo chupke se India mein ghus rahe the?",
          st("himalaya", "storm", fx=["blizzard"], chars=[{"type": "officer_in", "x": 0.2, "action": "fear"}, {"type": "colonel", "x": 0.8, "action": "talk", "flip": True}],
             namecard=[card("1942: WORLD WAR 2", y=0.16, w=900, size=80, bg="red")]),
          energy="high", sfx=["thud"]),
        L("लेकिन इन्वेस्टिगेशन हुई, तो पता चला कि ये हड्डियाँ, उस वॉर से बहुत, बहुत ज़्यादा पुरानी हैं।",
          "Lekin investigation hui, to pata chala ke yeh haddiyan, us war se bohat, bohat zyada purani hain.",
          st("himalaya", "night", skull={"x": 0.5, "y": 0.45, "w": 400, "at": 0.0}, namecard=[card("JAPANESE SOLDIERS?", y=0.85, w=900, size=70, bg="red", strike=True, strike_at=0.5)]),
          text="BOHAT PURANI!", sfx=["glass"]),
        L("उन्नीस सौ पचास के बाद, एंथ्रोपोलॉजिकल सर्वे ऑफ़ इंडिया ने भी इन पर स्टडी की।",
          "1950 ke baad, Anthropological Survey of India ne bhi in par study ki.",
          st("himalaya", "day", chars=[{"type": "scientist", "x": 0.2, "action": "talk"}, {"type": "ranger", "x": 0.8, "action": "idle", "flip": True}],
             namecard=[card("1950s", x=0.5, y=0.18, w=420, size=100, sub="Anthropological Survey of India")])),
        L("और दो हज़ार तीन में, नेशनल जियोग्राफ़िक की एक टीम, यहाँ से लगभग तीस स्केलेटन्स निकाल कर लाई। कुछ पर तो अभी भी मांस बचा हुआ था, क्योंकि ठंड ने उन्हें फ़्रिज की तरह रखा हुआ था।",
          "Aur 2003 mein, National Geographic ki ek team, yahan se taqreeban 30 skeletons nikaal kar laayi. Kuch par to abhi bhi maas bacha hua tha, kyunke thand ne unhein fridge ki tarah rakha hua tha.",
          fact(("2003", "National Geographic team", "white"), ("~30", "Skeletons nikaale", "yellow")), energy="high", sfx=["ding"]),
    ]})

# ---------------- CH3: purani theory ----------------
scenes.append({
    "type": "stage", "bg": "lakeshore", "mood": "storm", "fx": ["hail"], "chapter": "Toofan wali theory", "music": "frost_dark", "tension": 0.6,
    "procession": {"at": 0.0, "n": 15, "parasols": True, "y0": 0.98, "y1": 0.78, "x0": 0.02, "x1": 0.9},
    "lines": [
        L("फिर सालों तक एक ही थ्योरी चली: एक बड़ा ग्रुप, पहाड़ पार कर रहा था, और अचानक एक बहुत ख़तरनाक ओलों वाला तूफ़ान आ गया।",
          "Phir saalon tak ek hi theory chali: ek bara group, pahaad paar kar raha tha, aur achanak ek bohat khatarnak olon wala toofan aa gaya.",
          energy="high", text="OLON KA TOOFAN", sfx=["thunder"]),
        L("एक पुरानी कार्बन डेटिंग ने, इसे नौवीं सेंचुरी के आसपास बताया।",
          "Ek purani carbon dating ne, ise 9th century ke aaspaas bataya.",
          stock("old bones archaeology lab", st("himalaya", "day", timeline={"at": 0.0, "from": 600, "to": 2000, "points": [{"year": 850, "label": "~850 CE", "color": "orange"}]}))),
        L("और यहाँ के गाँवों में एक लोकल कहानी है। कन्नौज के एक राजा, अपने पूरे ग्रुप के साथ, यहाँ तूफ़ान में फँस गए थे।",
          "Aur yahan ke gaon mein ek local kahani hai. Kannauj ke ek raja, apne poore group ke saath, yahan toofan mein phans gaye the.",
          st("himalaya", "storm", fx=["blizzard"], chars=[{"type": "raja", "x": 0.3, "action": "fear"}, {"type": "pilgrim", "x": 0.55, "action": "fear", "seed": 2},
                                                          {"type": "pilgrim", "x": 0.75, "action": "fear", "seed": 5}],
             namecard=[card("RAJA JASDHAVAL", x=0.5, y=0.14, w=760, size=80, sub="Local kahani", bg="red")])),
        L("उत्तराखंड में हर बारह साल में, नंदा देवी की एक बड़ी यात्रा निकलती है। नंदा देवी राज जात।",
          "Uttarakhand mein har 12 saal mein, Nanda Devi ki ek bari yatra nikalti hai. Nanda Devi Raj Jat.",
          stock("Kedarnath pilgrims trek", st("himalaya", "dusk", procession={"at": 0.0, "n": 18, "parasols": True, "y0": 0.98, "y1": 0.8, "x0": 0.0, "x1": 1.0})),
          text="HAR 12 SAAL", sfx=["bell"]),
        L("एक पुराने फ़ोक सॉन्ग में आता है, कि एक यात्रा में, लोगों ने इस सेक्रेड जगह के रूल्स तोड़े। और गुस्से में देवी ने आसमान से, लोहे के गोले बरसाए।",
          "Ek purane folk song mein aata hai, ke ek yatra mein, logon ne is sacred jagah ke rules tode. Aur gusse mein devi ne aasmaan se, lohe ke gole barsaye.",
          stock("dark storm clouds lightning mountains", st("lakeshore", "night", fx=["hail"])), energy="high", sfx=["thunder"]),
        L("और कमाल की बात: कुछ खोपड़ियों पर ऐसे फ़्रैक्चर मिले, जो शायद बड़े ओलों की वजह से आए।",
          "Aur kamaal ki baat: kuch khopdiyon par aise fracture mile, jo shayad bade olon ki wajah se aaye.",
          st("himalaya", "storm", fx=["blizzard"], skull={"x": 0.5, "y": 0.48, "w": 420, "at": 0.0, "crack_at": 0.3, "label": "FRACTURE"}),
          energy="high", punch=["zoom"], sfx=["glass"]),
        L("साथ में ऐसे छाते भी मिले, जैसे इस यात्रा में इस्तेमाल होते हैं। तो कहानी लगभग पूरी लग रही थी।",
          "Saath mein aise chhaate bhi mile, jaise is yatra mein istemaal hote hain. To kahani taqreeban poori lag rahi thi.",
          st("lakeshore", "dusk", procession={"at": 0.0, "n": 9, "parasols": True, "y0": 0.98, "y1": 0.8, "x0": 0.1, "x1": 0.9},
             namecard=[card("CHHAATE BHI MILE", y=0.2, w=800, size=80, bg="red")])),
    ]})

# ---------------- CH4: DNA ----------------
scenes.append({
    "type": "stage", "bg": "himalaya", "mood": "night", "chapter": "DNA ka twist", "music": "frost_tension", "tension": 0.6,
    "dna": {"x": 0.22, "y": 0.5, "h": 0.75, "at": 0.05, "groups": DNA_GROUPS, "step": 0.25},
    "lines": [
        L("फिर दो हज़ार उन्नीस में, इंडिया, अमेरिका और जर्मनी के साइंटिस्ट्स ने, अड़तीस स्केलेटन्स का पूरा DNA पढ़ा। और नेचर कम्युनिकेशन्स जर्नल में रिपोर्ट छपी।",
          "Phir 2019 mein, India, America aur Germany ke scientists ne, 38 skeletons ka poora DNA parha. Aur Nature Communications journal mein report chhapi.",
          sfx=["pop"]),
        L("इसके लिए उन्होंने हड्डियों से थोड़ा सा पाउडर निकाला, और उससे पूरा जीनोम पढ़ा। ये इंडिया से निकला, अब तक का पहला पूरा एन्शियंट DNA डेटा था।",
          "Is ke liye unhon ne haddiyon se thoda sa powder nikaala, aur us se poora genome parha. Yeh India se nikla, ab tak ka pehla poora ancient DNA data tha.",
          stock("laboratory pipette test tubes", st("office", "day", chars=[{"type": "scientist_f", "x": 0.3, "action": "talk"}])), text="PEHLA ANCIENT DNA"),
        L("रिज़ल्ट? सबको हैरान कर दिया।",
          "Result? Sab ko hairaan kar diya.",
          stock("scientist looking microscope", st("himalaya", "day", chars=[{"type": "scientist", "x": 0.3, "action": "shock"}, {"type": "scientist_f", "x": 0.7, "action": "shock", "flip": True}])),
          energy="high", sfx=["boom"]),
        L("तेईस लोग साउथ एशियन थे, यानी आज के इंडिया, पाकिस्तान वाले लोगों जैसे।",
          "23 log South Asian the, yani aaj ke India, Pakistan wale logon jaise.",
          fact(("23", "South Asian", "yellow")), sfx=["ding"]),
        L("लेकिन चौदह लोग, ईस्टर्न मेडिटेरेनियन के थे। यानी आज के ग्रीस और क्रीट आइलैंड वाले लोगों जैसे!",
          "Lekin 14 log, eastern Mediterranean ke the. Yani aaj ke Greece aur Crete island wale logon jaise!",
          {"type": "map", "view": [50, 33, 60], "to": [55, 32, 55],
           "markers": [{"name": "Crete", "lon": 24.9, "lat": 35.24, "at": 0.15, "kind": "star", "color": "blue"},
                       {"name": "Roopkund", "lon": 79.73, "lat": 30.26, "at": 0.3, "kind": "star", "color": "red"}],
           "arrows": [{"from": [24.9, 35.24], "to": [79.73, 30.26], "at": 0.35, "dur": 0.5, "color": "blue", "bend": 0.2}]},
          energy="high", text="GREECE SE HIMALAYA?", sfx=["whoosh"]),
        L("और एक इंसान, साउथ ईस्ट एशिया का था।",
          "Aur ek insaan, South East Asia ka tha.",
          stock("Malaysia rainforest aerial", st("himalaya", "dusk", namecard=[card("1", y=0.42, w=300, size=160, sub="Southeast Asian", bg="green")]))),
        L("कोई भी किसी का रिश्तेदार नहीं था। और दोनों बड़े ग्रुप्स का खाना भी, बिल्कुल अलग था।",
          "Koi bhi kisi ka rishtedaar nahi tha. Aur dono bade groups ka khana bhi, bilkul alag tha.",
          stock("Indian food thali", st("himalaya", "night", namecard=[card("KOI RISHTEDAAR NAHI", y=0.35, w=980, size=80, bg="grey"), card("KHANA BHI ALAG", y=0.62, w=760, size=80, at=0.45, bg="blue")]))),
    ]})

# ---------------- CH5: 1000 saal ----------------
scenes.append({
    "type": "stage", "bg": "himalaya", "mood": "dusk", "chapter": "1000 saal ka farq", "music": "frost_dark", "tension": 0.5,
    "timeline": {"at": 0.05, "from": 600, "to": 2000, "points": [{"year": 800, "label": "South Asian", "color": "orange"}, {"year": 1800, "label": "Mediterranean", "color": "blue"}], "gap": "~1000 SAAL!"},
    "lines": [
        L("कार्बन डेटिंग एक ऐसा तरीक़ा है, जिससे पता चलता है कि कोई हड्डी कितनी पुरानी है। और यहाँ उसने बड़ा राज़ खोला।",
          "Carbon dating ek aisa tareeqa hai, jis se pata chalta hai ke koi haddi kitni purani hai. Aur yahan us ne bara raaz khola.",
          stock("hourglass sand time", st("office", "night")), sfx=["tick"]),
        L("और अब असली झटका। साउथ एशियन लोग, लगभग आठ सौ CE के आसपास मरे थे।",
          "Aur ab asli jhatka. South Asian log, taqreeban 800 CE ke aaspaas mare the.", sfx=["pop"]),
        L("और मेडिटेरेनियन ग्रुप? लगभग अठारह सौ CE में। यानी करीब एक हज़ार साल बाद!",
          "Aur Mediterranean group? Taqreeban 1800 CE mein. Yani kareeb 1000 saal baad!",
          fact(("~800 CE", "South Asian group", "white"), ("~1800 CE", "Mediterranean group", "yellow")), energy="high", sfx=["boom"]),
        L("यानी एक तूफ़ान, एक रात वाली कहानी, अब टूट चुकी थी।",
          "Yani ek toofan, ek raat wali kahani, ab toot chuki thi.",
          stock("ice breaking cracking", st("roopkund", "storm", ice={"at": 0.0, "until": 0.9})), text="THEORY TOOT GAYI", sfx=["glass"]),
        L("साउथ एशियन लोग भी शायद एक ही बार में नहीं, बल्कि अलग-अलग टाइम पर यहाँ मरे। जबकि मेडिटेरेनियन ग्रुप, शायद एक ही इवेंट में।",
          "South Asian log bhi shayad ek hi baar mein nahi, balki alag alag time par yahan mare. Jabke Mediterranean group, shayad ek hi event mein.",
          st("roopkund", "night", bones=[{"x": 0.3, "y": 0.86, "w": 0.3, "n": 10, "at": 0.0, "seed": 9}, {"x": 0.72, "y": 0.86, "w": 0.3, "n": 10, "at": 0.45, "seed": 10, "glow": True}])),
        L("लड़ाई भी नहीं हुई थी। कोई हथियार नहीं मिला, और मरने वालों में आदमी और औरतें दोनों थे। सब हेल्दी भी थे, तो बीमारी वाली बात भी नहीं बनती।",
          "Ladai bhi nahi hui thi. Koi hathiyaar nahi mila, aur marne walon mein aadmi aur auratein dono the. Sab healthy bhi the, to beemari wali baat bhi nahi banti.",
          fact(("0", "Hathiyaar", "white"), ("HEALTHY", "Beemari nahi", "yellow"))),
    ]})

# ---------------- CH6: sawal ----------------
scenes.append({
    "type": "stage", "bg": "roopkund", "mood": "night", "fx": ["fog"], "chapter": "Sab se bara sawal", "music": "frost_dark", "tension": 0.6,
    "bones": {"x": 0.5, "y": 0.62, "w": 0.4, "n": 12, "at": 0.0, "seed": 12, "glow": True},
    "lines": [
        L("अब सबसे बड़ा सवाल: अठारह सौ के आसपास, ग्रीस की तरफ़ के लोग, हिमालय की इस झील पर क्या कर रहे थे?",
          "Ab sab se bara sawal: 1800 ke aaspaas, Greece ki taraf ke log, Himalaya ki is jheel par kya kar rahe the?",
          energy="high", text="YAHAN KYA KAR RAHE THE?", sfx=["riser"]),
        L("स्टडी के एक साइंटिस्ट, नीरज राय ने साफ़ कहा: हम ये नहीं बता पाए, कि वो यहाँ क्यों आए थे।",
          "Study ke ek scientist, Niraj Rai ne saaf kaha: hum yeh nahi bata paaye, ke woh yahan kyun aaye the.",
          stock("scientist reading research paper", st("himalaya", "day", namecard=[card("NIRAJ RAI", y=0.2, w=600, size=90, sub="Scientist, 2019 study")], chars=[{"type": "scientist", "x": 0.8, "action": "talk", "flip": True}]))),
        L("और स्टडी की लीड रिसर्चर, ईडन हार्नी ने भी कहा: ये बिल्कुल वो नहीं था, जिसकी हमें उम्मीद थी।",
          "Aur study ki lead researcher, Eadaoin Harney ne bhi kaha: yeh bilkul woh nahi tha, jis ki hamein umeed thi.",
          st("roopkund", "day", chars=[{"type": "scientist_f", "x": 0.18, "action": "shock"}], namecard=[card("EADAOIN HARNEY", x=0.6, y=0.18, w=760, size=80, sub="Lead researcher")])),
        L("क्या वो भी यात्रा पर आए थे? एक रिसर्चर, विलियम सैक्स, कहते हैं कि ये बात समझ में नहीं आती।",
          "Kya woh bhi yatra par aaye the? Ek researcher, William Sax, kehte hain ke yeh baat samajh mein nahi aati.",
          stock("mountain temple bells India", st("himalaya", "dusk", namecard=[card("YATRA PAR?", y=0.4, w=700, size=100, bg="grey")]))),
        L("तो दो वर्ज़न बचते हैं। लोकल लोग कहते हैं: देवी का गुस्सा और ओलों का तूफ़ान। साइंस कहती है: अलग-अलग टाइम पर आए अलग-अलग लोग, और असली वजह अभी तक नहीं पता।",
          "To do version bachte hain. Local log kehte hain: devi ka gussa aur olon ka toofan. Science kehti hai: alag alag time par aaye alag alag log, aur asli wajah abhi tak nahi pata.",
          fact(("VERSION 1", "Devi ka gussa + ole", "white"), ("VERSION 2", "Alag log, wajah abhi nahi pata", "yellow"))),
    ]})

# ---------------- ENDING ----------------
scenes.append({
    "type": "stage", "bg": "himalaya", "mood": "day", "chapter": "Aaj ki jheel", "music": "frost", "tension": 0.2,
    "chars": [{"type": "trekker", "x": 0.25, "action": "talk"}],
    "namecard": card("TREKKERS: HADDIYAN MAT UTHAYEIN", y=0.2, w=1300, size=70, bg="red"),
    "lines": [
        L("और आज एक नई मुश्किल है। ट्रेकर्स और टूरिस्ट्स, सुवेनियर के तौर पर हड्डियाँ उठा ले जाते हैं।",
          "Aur aaj ek nayi mushkil hai. Trekkers aur tourists, souvenir ke taur par haddiyan utha le jate hain.", sfx=["thud"]),
        L("चमोली के डिस्ट्रिक्ट मजिस्ट्रेट ने तो यहाँ तक रिपोर्ट किया, कि लोग खच्चरों पर लाद कर स्केलेटन्स ले जा रहे थे।",
          "Chamoli ke district magistrate ne to yahan tak report kiya, ke log khachchar par laad kar skeletons le ja rahe the.",
          stock("mules carrying load mountain", st("roopkund", "dusk", procession={"at": 0.0, "n": 8, "y0": 0.98, "y1": 0.7, "x0": 0.9, "x1": 0.3}))),
        L("अगर ऐसे ही चलता रहा, तो शायद एक दिन, ये प्रूफ़ ही ग़ायब हो जाएँ, और ये राज़ हमेशा के लिए दफ़्न रह जाए।",
          "Agar aise hi chalta raha, to shayad ek din, yeh proof hi ghaayab ho jaye, aur yeh raaz hamesha ke liye dafn reh jaye.",
          stock("snow covering mountain lake", st("roopkund", "night", fx=["blizzard"], ice={"at": 0.0, "until": 0.05})), energy="calm"),
        L("तो आपको क्या लगता है? तूफ़ान, देवी का गुस्सा, या कुछ और? कमेंट में ज़रूर बताइए।",
          "To aap ko kya lagta hai? Toofan, devi ka gussa, ya kuch aur? Comment mein zaroor bataiye.",
          stock("starry night sky mountains", st("himalaya", "night", fx=["fog"]))),
        L("और ऐसे ही अनसॉल्व्ड मिस्ट्रीज़ के लिए, इनफ़िनिट अपलिफ़्ट को सब्सक्राइब कीजिए। मिलते हैं अगली वीडियो में।",
          "Aur aise hi unsolved mysteries ke liye, Infinite Uplift ko subscribe kijiye. Milte hain agli video mein.",
          st("roopkund", "dusk", bones={"x": 0.5, "y": 0.86, "w": 0.6, "n": 16, "at": 0.0, "seed": 14}, fx=["fog"]), energy="high", subscribe=True),
    ]})

for sc in scenes:
    base = {k: v for k, v in sc.items() if k not in ("lines", "chapter", "music", "tension", "tag", "sfx")}
    ls = sc["lines"]
    if ls and "visual" in ls[0]:
        for l in ls[1:]:
            if "visual" not in l:
                l["visual"] = base
                break

story = {
    "slug": SLUG,
    "title": "Roopkund: Skeleton Lake Ka Raaz",
    "voice": "parler",
    "tts_speed": 1.15,
    "style": "himalaya_ice",
    "stock_avoid": ["church", "cathedral", "christmas", "fireworks", "egypt", "halloween", "usa", "american", "zombie"],
    "music_mood": "frost",
    "music_db": -18,
    "duck_db": -6,
    "subscribe_at": 0.5,
    "thumbnail": {"at": 0.5, "text": "SKELETON LAKE", "tag": "800 KANKAAL KA RAAZ", "size": 140,
                  "visual": {"type": "stage", "bg": "roopkund", "mood": "dusk", "fx": ["fog"],
                             "bones": {"x": 0.5, "y": 0.84, "w": 0.75, "n": 26, "at": 0.0, "glow": True}}},
    "youtube": {
        "titles": [
            "Roopkund Skeleton Lake: Hundreds of Skeletons in the Himalayas and a DNA Twist",
            "Roopkund: Himalaya Ki Jheel Mein 800 Kankaal Kahan Se Aaye?",
            "Why Were Mediterranean People Found Dead in a Himalayan Lake? The Roopkund Mystery",
        ],
        "description": "High in the Indian Himalayas, more than 5,000 metres up in Uttarakhand, there is a small lake surrounded by the bones of hundreds of people: Roopkund, the Skeleton Lake. For decades everyone believed they all died in one deadly hailstorm. Then a 2019 DNA study changed everything.\n\nIn this video: the 1942 discovery by a forest ranger, the World War II fear of Japanese soldiers, the hailstorm theory and the skull fractures, the folk song of Nanda Devi and the Raj Jat pilgrimage, the Nature Communications study of 38 skeletons (South Asian, eastern Mediterranean and Southeast Asian people), the 1000-year gap between the deaths, and the questions science still cannot answer.\n\nWhere sources disagree, we show you both versions.\n\nWhat do you think happened at Roopkund? Tell us in the comments and subscribe to Infinite Uplift for more unsolved mysteries.",
        "hashtags": ["#Roopkund", "#SkeletonLake", "#Mystery", "#Himalaya", "#History"],
        "tags": ["roopkund", "roopkund lake", "skeleton lake", "roopkund mystery", "skeleton lake india", "himalaya mystery",
                 "roopkund dna study", "mediterranean skeletons india", "nanda devi raj jat", "uttarakhand mystery", "unsolved mysteries",
                 "roopkund trek", "mystery in hindi", "mystery in urdu", "history in hindi", "infinite uplift"],
    },
    "sources": [
        "https://en.wikipedia.org/wiki/Roopkund",
        "https://www.nature.com/articles/s41467-019-11357-9",
        "https://www.broadinstitute.org/publications/broad613121",
        "https://www.nationalgeographic.com/culture/article/dna-study-deepens-mystery-lake-skeletons-roopkund",
        "https://www.shh.mpg.de/1438702/roopkund-lake-nayak",
        "https://oeb.harvard.edu/news/ancient-dna-reveals-mediterranean-migrants-india",
    ],
    "scenes": scenes,
}
out = f"/home/claude/infinite-uplift-studio/stories/{SLUG}"
os.makedirs(out, exist_ok=True)
json.dump(story, open(out + "/story.json", "w"), ensure_ascii=False, indent=1)
words = sum(len(l["say"].split()) for s in scenes for l in s["lines"])
print("lines", sum(len(s["lines"]) for s in scenes), "words", words, "≈ min", round(words / 175, 1))
