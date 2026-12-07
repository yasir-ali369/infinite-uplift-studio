import json, os

SLUG = "012-kaala-taj-mahal-sach-ya-kahani"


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


def card(text, x=0.5, y=0.2, w=700, at=0.05, sub=None, bg="gold", **kw):
    d = {"text": text, "bg": bg, "x": x, "y": y, "w": w, "at": at}
    if sub:
        d["sub"] = sub
    d.update(kw)
    return d


TAJ_W = {"x": 0.3, "y": 0.62, "w": 640, "reflect": True, "glow": True}
scenes = []

# ---------------- HOOK ----------------
scenes.append({
    "type": "stage", "bg": "yamuna", "mood": "night", "fx": ["gold_dust"], "chapter": "Intro", "music": "raag_dark", "tension": 0.5,
    "taj": TAJ_W,
    "lines": [
        L("आगरा में यमुना नदी के किनारे खड़ा है, दुनिया का सबसे फ़ेमस सफ़ेद टूम, ताज महल। लेकिन क्या नदी के उस पार, एक काला ताज महल भी बनना था?",
          "Agra mein Yamuna nadi ke kinare khada hai, duniya ka sab se famous safed tomb, Taj Mahal. Lekin kya nadi ke us paar, ek kaala Taj Mahal bhi banna tha?",
          energy="high", text="KAALA TAJ MAHAL?", sfx=["riser"]),
        L("पूरा काले मार्बल का, बिल्कुल ताज जैसा। और दोनों के बीच, नदी के ऊपर एक ब्रिज?",
          "Poora kaale marble ka, bilkul Taj jaisa. Aur dono ke beech, nadi ke upar ek bridge?",
          st("yamuna", "night", taj=[{"x": 0.25, "y": 0.62, "w": 560, "reflect": True}, {"x": 0.75, "y": 0.62, "w": 560, "tone": "black", "reflect": "dark", "at": 0.15}],
             bridge={"x0": 0.4, "x1": 0.6, "y": 0.6, "at": 0.45, "until": 0.85, "tone": "ghost", "arches": 6}),
          energy="high", sfx=["boom"]),
        L("आज भी आगरा में कई गाइड्स, टूरिस्ट्स को ये कहानी बड़े मज़े से सुनाते हैं।",
          "Aaj bhi Agra mein kai guides, tourists ko yeh kahani bade maze se sunate hain.",
          stock("Taj Mahal tourists crowd", st("garden", "day", taj={"x": 0.5, "y": 0.5, "w": 360}))),
        L("लेकिन ये कहानी आई कहाँ से? और नदी के उस पार, खुदाई में असल में क्या मिला?",
          "Lekin yeh kahani aayi kahan se? Aur nadi ke us paar, khudai mein asal mein kya mila?",
          stock("archaeology excavation dig site", st("garden", "dusk", stones={"x": 0.5, "y": 0.75, "w": 1300})),
          text="KHUDAI MEIN KYA MILA?", punch=["zoom"], sfx=["thud"]),
        L("और आख़िर में एक ऐसा ट्विस्ट, जो शायद इस पूरी कहानी का असली जवाब है।",
          "Aur aakhir mein ek aisa twist, jo shayad is poori kahani ka asli jawab hai.",
          stock("Taj Mahal Yamuna river view", st("garden", "night", taj={"x": 0.5, "y": 0.5, "w": 300})), energy="high", sfx=["riser"]),
    ]})

scenes.append({
    "type": "title", "text": "KAALA TAJ MAHAL", "kicker": "SACH YA KAHANI?", "sub": "Agra, 17th century", "bg": "palace", "mood": "night", "music": "raag",
    "lines": [L("चलिए, शुरू से शुरू करते हैं।", "Chaliye, shuru se shuru karte hain.", energy="high", sfx=["boom"])]})

# ---------------- CH1: Taj kaise bana ----------------
scenes.append({
    "type": "stage", "bg": "palace", "mood": "night", "chapter": "Taj Mahal kaise bana", "music": "raag_calm", "tension": 0.2, "tag": "AGRA, 1631",
    "chars": [{"type": "mughal", "x": 0.32, "action": "talk"}, {"type": "begum", "x": 0.68, "action": "idle", "flip": True}],
    "namecard": [card("SHAH JAHAN", x=0.32, y=0.16, w=560, size=90), card("MUMTAZ MAHAL", x=0.68, y=0.16, w=600, at=0.3, size=90)],
    "lines": [
        L("कहानी शुरू होती है, सोलह सौ इकत्तीस में। मुग़ल बादशाह शाह जहाँ, और उनकी सबसे प्यारी वाइफ़, मुमताज़ महल।",
          "Kahani shuru hoti hai, 1631 mein. Mughal badshah Shah Jahan, aur un ki sab se pyari wife, Mumtaz Mahal.", sfx=["pop"]),
        L("सत्रह जून, सोलह सौ इकत्तीस को, अपने चौदहवें बच्चे की डिलीवरी के वक़्त, मुमताज़ इस दुनिया से चली गईं।",
          "17 June 1631 ko, apne 14ve bachche ki delivery ke waqt, Mumtaz is duniya se chali gayin.",
          stock("oil lamp flame in darkness", st("palace", "dusk", fx=["petals"])), energy="calm", sfx=["bell"]),
        L("कहते हैं शाह जहाँ बिल्कुल टूट गए। और उन्होंने अपनी वाइफ़ के लिए, दुनिया का सबसे ख़ूबसूरत टूम बनाने का प्लान बनाया।",
          "Kehte hain Shah Jahan bilkul toot gaye. Aur unhon ne apni wife ke liye, duniya ka sab se khoobsurat tomb banane ka plan banaya.",
          stock("red rose petals falling dark", st("hall", "night", fx=["petals"])), energy="calm"),
        L("जगह चुनी गई, आगरा में यमुना नदी का किनारा। और काम शुरू हुआ, सोलह सौ बत्तीस में।",
          "Jagah chuni gayi, Agra mein Yamuna nadi ka kinara. Aur kaam shuru hua, 1632 mein.",
          st("field", "dusk", taj={"x": 0.5, "y": 0.84, "w": 700, "tone": "ghost"},
             namecard=[card("AGRA", x=0.5, y=0.18, w=520, size=110, sub="Yamuna ka kinara")],
             chars=[{"type": "mughal", "x": 0.14, "action": "talk"}, {"type": "architect", "x": 0.86, "action": "idle", "flip": True}]), sfx=["pop"]),
        L("बीस हज़ार से ज़्यादा वर्कर्स और आर्टिस्ट्स, सालों तक इस पर काम करते रहे।",
          "20,000 se zyada workers aur artists, saalon tak is par kaam karte rahe.",
          st("field", "dusk", taj={"x": 0.5, "y": 0.84, "w": 760, "at": 0.0, "until": 0.95},
             chars=[{"type": "mason", "x": 0.12, "action": "march", "x2": 0.22}, {"type": "mason", "x": 0.9, "action": "idle", "flip": True, "seed": 3},
                    {"type": "architect", "x": 0.78, "action": "talk", "flip": True}]),
          energy="high", text="20,000+ WORKERS", sfx=["thud"]),
        L("सफ़ेद मार्बल आया, राजस्थान के मकराना से।",
          "Safed marble aaya, Rajasthan ke Makrana se.",
          stock("white marble quarry", st("lot", "day"))),
        L("दीवारों में पत्थर काट कर फूलों के डिज़ाइन बनाए गए, और उनमें रंगीन पत्थर भरे गए।",
          "Deewaron mein patthar kaat kar phoolon ke design banaye gaye, aur un mein rangeen patthar bhare gaye.",
          stock("marble inlay flower pattern", st("hall", "day")), energy="calm"),
        L("मेन टूम सोलह सौ अड़तालीस में पूरा हुआ, और पूरा कॉम्प्लेक्स, लगभग सोलह सौ तिरपन तक।",
          "Main tomb 1648 mein poora hua, aur poora complex, taqreeban 1653 tak.",
          fact(("1632", "Kaam shuru", "white"), ("1648", "Main tomb ready", "yellow"), ("1653", "Poora complex", "white")), sfx=["ding"]),
        L("उस वक़्त ख़र्च आया, लगभग तीन करोड़ बीस लाख रुपये। आज के हिसाब से एक एस्टिमेट है, लगभग आठ सौ सत्ताईस मिलियन डॉलर।",
          "Us waqt kharch aaya, taqreeban 3 crore 20 lakh rupaye. Aaj ke hisaab se ek estimate hai, taqreeban 827 million dollar.",
          fact(("₹3.2 CRORE", "Us waqt ka kharch", "white"), ("$827 MILLION", "2015 ka ek estimate", "yellow")), sfx=["cash"]),
        L("और जो बना, वो आज भी दुनिया की सबसे ख़ूबसूरत बिल्डिंग्स में गिना जाता है।",
          "Aur jo bana, woh aaj bhi duniya ki sab se khoobsurat buildings mein gina jata hai.",
          stock("Taj Mahal sunrise", st("field", "day", taj={"x": 0.5, "y": 0.84, "w": 760})), energy="high"),
    ]})

# ---------------- CH2: kaala taj ki kahani ----------------
scenes.append({
    "type": "stage", "bg": "palace", "mood": "grey", "chapter": "Kaala Taj ki kahani", "music": "raag_dark", "tension": 0.5,
    "taj": {"x": 0.5, "y": 0.66, "w": 420, "tone": "black", "glow": True, "at": 0.25},
    "chars": [{"type": "mughal", "x": 0.18, "action": "talk"}, {"type": "architect", "x": 0.84, "action": "idle", "flip": True}],
    "lines": [
        L("अब आती है वो कहानी, जो आज तक सुनाई जाती है। शाह जहाँ चाहते थे, कि उनका अपना टूम भी, बिल्कुल ताज जैसा बने। लेकिन सफ़ेद नहीं, काला।",
          "Ab aati hai woh kahani, jo aaj tak sunai jati hai. Shah Jahan chahte the, ke un ka apna tomb bhi, bilkul Taj jaisa bane. Lekin safed nahi, kaala.",
          energy="high", text="SAFED NAHI, KAALA!", sfx=["boom"]),
        L("नदी के उस पार, ठीक ताज के सामने। और दोनों के बीच, एक ब्रिज।",
          "Nadi ke us paar, theek Taj ke saamne. Aur dono ke beech, ek bridge.",
          st("field", "night", taj=[{"x": 0.26, "y": 0.8, "w": 520}, {"x": 0.74, "y": 0.8, "w": 520, "tone": "ghost", "at": 0.2}],
             bridge={"x0": 0.4, "x1": 0.6, "y": 0.78, "at": 0.5, "until": 0.9, "tone": "ghost", "arches": 6})),
        L("लेकिन ये प्लान कभी पूरा नहीं हुआ। क्यों?",
          "Lekin yeh plan kabhi poora nahi hua. Kyun?",
          stock("Agra Fort red sandstone walls", st("fort", "day")), text="KYUN?", punch=["zoom"], sfx=["thud"]),
        L("सोलह सौ सत्तावन में, शाह जहाँ बीमार पड़े, और उनके बेटों के बीच, गद्दी के लिए जंग छिड़ गई।",
          "1657 mein, Shah Jahan beemar pade, aur un ke beton ke beech, gaddi ke liye jang chhid gayi.",
          stock("horses galloping dust", st("field", "battle", chars=[{"type": "prince", "x": 0.3, "action": "march"}, {"type": "prince", "x": 0.7, "action": "march", "flip": True, "seed": 4}])),
          energy="high", sfx=["boom"]),
        L("सोलह सौ अट्ठावन में जीत हुई औरंगज़ेब की। और उसने अपने ही बाप को, आगरा फ़ोर्ट में हाउस अरेस्ट कर दिया।",
          "1658 mein jeet hui Aurangzeb ki. Aur usne apne hi baap ko, Agra Fort mein house arrest kar diya.",
          st("fort", "dusk", chars=[{"type": "mughal_old", "x": 0.2, "action": "fear"}, {"type": "prince", "x": 0.82, "action": "talk", "flip": True}],
             namecard=[card("AURANGZEB", x=0.82, y=0.14, w=520, size=90, bg="red")]),
          energy="high", text="HOUSE ARREST!", text_color="red", sfx=["thud"]),
        L("कहते हैं, फ़ोर्ट की एक खिड़की से, शाह जहाँ अपनी ज़िंदगी के आख़िरी आठ साल, बस ताज महल को देखते रहे।",
          "Kehte hain, fort ki ek khidki se, Shah Jahan apni zindagi ke aakhri 8 saal, bas Taj Mahal ko dekhte rahe.",
          st("fort", "night", chars=[{"type": "mughal_old", "x": 0.16, "action": "idle"}], fx=["gold_dust"]), energy="calm"),
        L("सोलह सौ छियासठ में उनकी मौत हुई। और उन्हें ताज महल के अंदर, मुमताज़ के बराबर में दफ़नाया गया।",
          "1666 mein un ki maut hui. Aur unhein Taj Mahal ke andar, Mumtaz ke barabar mein dafnaya gaya.",
          stock("Taj Mahal marble interior arches", st("hall", "dusk")), energy="calm", sfx=["bell"]),
        L("और यहीं से आता है, इस कहानी का सबसे बड़ा क्लू।",
          "Aur yahin se aata hai, is kahani ka sab se bara clue.",
          stock("Taj Mahal dome close up", st("garden", "dusk", taj={"x": 0.5, "y": 0.5, "w": 420})), text="CLUE", sfx=["riser"]),
        L("ताज के अंदर, सब कुछ बिल्कुल सिमेट्रिकल है। मुमताज़ की क़ब्र एग्ज़ैक्ट सेंटर में है। लेकिन शाह जहाँ की क़ब्र, साइड में है।",
          "Taj ke andar, sab kuch bilkul symmetrical hai. Mumtaz ki qabr exact centre mein hai. Lekin Shah Jahan ki qabr, side mein hai.",
          st("hall", "night", namecard=[card("MUMTAZ", x=0.5, y=0.45, w=460, size=80, sub="Exact centre"),
                                        card("SHAH JAHAN", x=0.82, y=0.45, w=460, size=70, at=0.45, sub="Side mein", bg="grey")]), sfx=["pop"]),
        L("पूरे ताज में, सिर्फ़ यही एक चीज़ सिमेट्रिकल नहीं। तो कुछ लोग कहते हैं: शायद उनकी क़ब्र, यहाँ होनी ही नहीं थी।",
          "Poore Taj mein, sirf yahi ek cheez symmetrical nahi. To kuch log kehte hain: shayad un ki qabr, yahan honi hi nahi thi.",
          fact(("SIRF 1 CHEEZ", "Jo symmetrical nahi", "yellow"), ("SHAYAD?", "Qabr kahin aur honi thi", "white")), energy="high"),
    ]})

# ---------------- CH3: baat aayi kahan se ----------------
scenes.append({
    "type": "stage", "bg": "palace", "mood": "day", "chapter": "Yeh baat aayi kahan se?", "music": "raag", "tension": 0.3,
    "chars": [{"type": "traveller", "x": 0.25, "action": "talk"}, {"type": "mughal", "x": 0.78, "action": "idle", "flip": True}],
    "namecard": card("JEAN-BAPTISTE TAVERNIER", x=0.5, y=0.14, w=1100, size=80, sub="French traveller + jewel trader"),
    "lines": [
        L("अब सवाल ये, कि काले ताज की बात, सबसे पहले किसने कही? जवाब है, एक फ़्रेंच ट्रैवलर और जूलरी का बिज़नेसमैन, ज़्यां बैप्टिस्ट टैवर्नियर।",
          "Ab sawal yeh, ke kaale Taj ki baat, sab se pehle kisne kahi? Jawab hai, ek French traveller aur jewellery ka businessman, Jean-Baptiste Tavernier.",
          sfx=["pop"]),
        L("वो कई बार इंडिया आया, और सोलह सौ पैंसठ में आगरा भी पहुँचा।",
          "Woh kai baar India aaya, aur 1665 mein Agra bhi pahuncha.",
          {"type": "map", "view": [30, 38, 70], "to": [62, 30, 45],
           "markers": [{"name": "Paris", "lon": 2.35, "lat": 48.85, "at": 0.1, "kind": "dot", "color": "blue"},
                       {"name": "Agra", "lon": 78.01, "lat": 27.18, "at": 0.6, "kind": "star", "color": "red"}],
           "arrows": [{"from": [2.35, 48.85], "to": [78.01, 27.18], "at": 0.2, "dur": 0.5, "color": "red", "bend": 0.2}]}, sfx=["whoosh"]),
        L("वापस जा कर उसने अपनी ट्रैवल बुक लिखी, जो फ़्रांस में छपी, और यूरोप में बहुत पढ़ी गई।",
          "Wapas ja kar usne apni travel book likhi, jo France mein chhapi, aur Europe mein bohat parhi gayi.",
          st("hall", "night", openbook={"title": "LES SIX VOYAGES", "w": 820, "x": 0.5, "y": 0.62})),
        L("उस बुक में एक लाइन है: शाह जहाँ ने नदी के उस पार, अपना टूम बनाना शुरू किया था। लेकिन बेटों की जंग ने, ये प्लान रोक दिया।",
          "Us book mein ek line hai: Shah Jahan ne nadi ke us paar, apna tomb banana shuru kiya tha. Lekin beton ki jang ne, yeh plan rok diya.",
          st("hall", "dusk", scroll={"title": "Tavernier", "x": 0.5, "y": 0.5, "w": 1300, "size": 44, "at": 0.0, "until": 0.7,
                                    "lines": ["\"Shah Jahan began to build his own tomb", "on the other side of the river,", "but the war with his sons interrupted his plan...\""]})),
        L("अब ध्यान दीजिए। इस लाइन में, काले रंग का कोई ज़िक्र ही नहीं है!",
          "Ab dhyaan dijiye. Is line mein, kaale rang ka koi zikr hi nahi hai!",
          st("office", "night", namecard=[card("BLACK MARBLE?", x=0.5, y=0.45, w=900, size=110, bg="black", strike=True, strike_at=0.45, sub="Line mein hai hi nahi!")]),
          energy="high", punch=["zoom"], sfx=["glass"]),
        L("काले मार्बल वाली बात, बाद में कहानियों और गाइडबुक्स में जुड़ती गई, और कहानी बढ़ती चली गई।",
          "Kaale marble wali baat, baad mein kahaniyon aur guidebooks mein judti gayi, aur kahani badhti chali gayi.",
          stock("old book pages turning", st("hall", "grey"))),
        L("और सबसे बड़ी बात: उस टाइम के मुग़ल रिकॉर्ड्स में, ऐसे किसी प्लान का कोई पक्का ज़िक्र नहीं मिलता। सोर्स बस एक ही है, टैवर्नियर।",
          "Aur sab se bari baat: us time ke Mughal records mein, aise kisi plan ka koi pakka zikr nahi milta. Source bas ek hi hai, Tavernier.",
          fact(("1 SOURCE", "Sirf Tavernier", "yellow"), ("0", "Mughal records mein pakka zikr", "white")), sfx=["ding"]),
        L("तो अब चलते हैं, नदी के उस पार। देखते हैं वहाँ असल में क्या है।",
          "To ab chalte hain, nadi ke us paar. Dekhte hain wahan asal mein kya hai.",
          stock("boat on Yamuna river Agra", st("mountains", "dusk")), sfx=["whoosh"]),
    ]})

# ---------------- CH4: nadi ke us paar ----------------
scenes.append({
    "type": "stage", "bg": "garden", "mood": "night", "chapter": "Nadi ke us paar", "music": "raag_calm", "tension": 0.3, "tag": "MEHTAB BAGH",
    "taj": {"x": 0.5, "y": 0.5, "w": 340, "glow": True},
    "lines": [
        L("ताज के ठीक सामने, नदी के उस पार है, मेहताब बाग़। यानी मूनलाइट गार्डन। ये बाग़ शाह जहाँ ने, चाँदनी में ताज को देखने के लिए बनवाया था।",
          "Taj ke theek saamne, nadi ke us paar hai, Mehtab Bagh. Yani Moonlight Garden. Yeh bagh Shah Jahan ne, chaandni mein Taj ko dekhne ke liye banwaya tha.",
          sfx=["pop"]),
        L("पच्चीस एकड़ का ये गार्डन, ताज के बिल्कुल सामने, एक सीधी लाइन में है। और इसकी विड्थ भी, ताज कॉम्प्लेक्स जितनी ही है।",
          "25 acre ka yeh garden, Taj ke bilkul saamne, ek seedhi line mein hai. Aur is ki width bhi, Taj complex jitni hi hai.",
          st("garden", "day", taj={"x": 0.5, "y": 0.5, "w": 340}, namecard=[card("25 ACRE", x=0.2, y=0.72, w=420, size=80), card("SAME WIDTH", x=0.8, y=0.72, w=480, size=70, at=0.45)])),
        L("लेकिन ये गार्डन, फ़्लड वाले इलाक़े में था। बारिश के सीज़न में, बार-बार पानी भर जाता था।",
          "Lekin yeh garden, flood wale ilaqe mein tha. Baarish ke season mein, baar baar paani bhar jata tha.",
          stock("Yamuna river flood", st("field", "grey", fx=["rain"])), sfx=["thunder"]),
        L("सोलह सौ बावन में, औरंगज़ेब ने अपने फ़ादर को एक लेटर लिखा, कि फ़्लड की वजह से, इस बाग़ का बुरा हाल है।",
          "1652 mein, Aurangzeb ne apne father ko ek letter likha, ke flood ki wajah se, is bagh ka bura haal hai.",
          st("palace", "dusk", scroll={"title": "Aurangzeb ka letter, 1652", "x": 0.5, "y": 0.5, "w": 1100, "size": 46, "at": 0.0, "until": 0.6,
                                      "lines": ["Mehtab Bagh: flood ne", "sab kharab kar diya"]})),
        L("फिर लोग यहाँ से पत्थर उठा कर ले जाते रहे। और धीरे-धीरे पूरा गार्डन, मिट्टी के नीचे दब गया।",
          "Phir log yahan se patthar utha kar le jate rahe. Aur dheere dheere poora garden, mitti ke neeche dab gaya.",
          stock("Mughal ruins India", st("mountains", "grey"))),
        L("और यहाँ कुछ काले पत्थर दिखे। लोग बोले: यही है प्रूफ़! काले ताज का काम, यहीं शुरू हुआ था!",
          "Aur yahan kuch kaale patthar dikhe. Log bole: yahi hai proof! Kaale Taj ka kaam, yahin shuru hua tha!",
          st("garden", "dusk", stones={"x": 0.5, "y": 0.75, "w": 1300, "label": "KAALE PATTHAR!"}, chars=[{"type": "guide", "x": 0.1, "action": "talk"}]),
          energy="high", sfx=["boom"]),
        L("फिर उन्नीस सौ चौरानवे में, आर्कियोलॉजिकल सर्वे ऑफ़ इंडिया ने, यहाँ बड़ी खुदाई की।",
          "Phir 1994 mein, Archaeological Survey of India ne, yahan bari khudai ki.",
          stock("Mehtab Bagh Agra", st("lot", "grey")), sfx=["thud"]),
        L("और पता चला, वो काले पत्थर, असल में सफ़ेद मार्बल ही थे, जो वक़्त के साथ काले पड़ गए थे।",
          "Aur pata chala, woh kaale patthar, asal mein safed marble hi the, jo waqt ke saath kaale pad gaye the.",
          st("garden", "day", stones={"x": 0.5, "y": 0.75, "w": 1300, "turn_at": 0.3, "label": "ASAL MEIN SAFED!"}, chars=[{"type": "archaeologist", "x": 0.1, "action": "shock"}]),
          energy="high", punch=["flash"], sfx=["glass"]),
        L("साथ में मिला, आठ कोनों वाला एक बहुत बड़ा पूल, जिसमें पच्चीस फ़ाउंटेन्स लगे थे।",
          "Saath mein mila, 8 konon wala ek bohat bara pool, jis mein 25 fountains lage the.",
          st("garden", "night", taj={"x": 0.5, "y": 0.5, "w": 300}, pool={"x": 0.5, "y": 0.82, "w": 1300, "fountains": 25}), text="25 FOUNTAINS", sfx=["ding"]),
        L("यानी यहाँ एक ख़ूबसूरत गार्डन ज़रूर था। लेकिन किसी काले टूम की फ़ाउंडेशन, नहीं मिली।",
          "Yani yahan ek khoobsurat garden zaroor tha. Lekin kisi kaale tomb ki foundation, nahi mili.",
          stock("Mughal garden fountains", st("hall", "grey", namecard=[card("NO FOUNDATION", y=0.45, w=900, bg="grey")])), energy="calm"),
        L("दो वर्ज़न आज भी हैं। आगरा के कुछ लोग मानते हैं, कि काम शुरू हुआ था और रुक गया। लेकिन ज़्यादातर हिस्टोरियन्स, जैसे आर. नाथ, इसे बस एक मिथ मानते हैं।",
          "Do version aaj bhi hain. Agra ke kuch log maante hain, ke kaam shuru hua tha aur ruk gaya. Lekin zyada tar historians, jaise R. Nath, ise bas ek myth maante hain.",
          fact(("VERSION 1", "Kaam shuru hua, ruk gaya", "white"), ("VERSION 2", "Sirf ek myth (zyada tar historians)", "yellow"))),
    ]})

# ---------------- CH5: asli twist ----------------
scenes.append({
    "type": "stage", "bg": "yamuna", "mood": "dusk", "chapter": "Asli twist", "music": "raag", "tension": 0.5,
    "taj": {"x": 0.5, "y": 0.62, "w": 820, "reflect": True},
    "lines": [
        L("और अब, वो ट्विस्ट।", "Aur ab, woh twist.", energy="high", text="TWIST", sfx=["riser"]),
        L("दो हज़ार छह में, आर्कियोलॉजिस्ट्स ने, मेहताब बाग़ के उस पूल का एक हिस्सा, दोबारा बनाया।",
          "2006 mein, archaeologists ne, Mehtab Bagh ke us pool ka ek hissa, dobara banaya.",
          stock("stone masons working India", st("garden", "dusk", pool={"x": 0.5, "y": 0.82, "w": 1300, "fountains": 0},
                                                 chars=[{"type": "mason", "x": 0.12, "action": "idle"}]))),
        L("और जब उसमें पानी भरा गया, तो उस रुके हुए पानी में, सफ़ेद ताज की परछाई, बिल्कुल काली दिखने लगी।",
          "Aur jab us mein paani bhara gaya, to us ruke hue paani mein, safed Taj ki parchhai, bilkul kaali dikhne lagi.",
          st("garden", "night", taj={"x": 0.5, "y": 0.5, "w": 300, "glow": True}, pool={"x": 0.5, "y": 0.82, "w": 1300, "reflect": "dark", "taj_w": 640, "at": 0.2}),
          energy="high", text="KAALI PARCHHAI!", sfx=["boom"]),
        L("एक काला ताज महल। ठीक नदी के उस पार। बिल्कुल वहीं, जहाँ कहानी कहती है।",
          "Ek kaala Taj Mahal. Theek nadi ke us paar. Bilkul wahin, jahan kahani kehti hai.",
          st("yamuna", "night", taj={"x": 0.4, "y": 0.62, "w": 760, "reflect": "dark", "glow": True}, fx=["gold_dust"]),
          energy="high", text="YEH HAI KAALA TAJ?", punch=["flash"], sfx=["riser"]),
        L("शाह जहाँ को सिमेट्री बहुत पसंद थी। हो सकता है ये गार्डन बना ही इसलिए था, कि रात को चाँदनी में, ताज और उसका काला रिफ़्लेक्शन, एक साथ दिखें।",
          "Shah Jahan ko symmetry bohat pasand thi. Ho sakta hai yeh garden bana hi is liye tha, ke raat ko chaandni mein, Taj aur us ka kaala reflection, ek saath dikhein.",
          stock("Taj Mahal reflection water", st("yamuna", "day", taj={"x": 0.5, "y": 0.62, "w": 700, "reflect": True})), energy="calm"),
        L("शायद काला ताज, कभी पत्थर से बना ही नहीं। वो बस पानी में बना था।",
          "Shayad kaala Taj, kabhi patthar se bana hi nahi. Woh bas paani mein bana tha.",
          st("yamuna", "night", taj={"x": 0.62, "y": 0.62, "w": 700, "tone": "ghost", "reflect": True}, fx=["petals"]), energy="calm", sfx=["bell"]),
    ]})

# ---------------- ENDING ----------------
scenes.append({
    "type": "stage", "bg": "mountains", "mood": "dusk", "chapter": "Aakhri baat", "music": "raag_calm", "tension": 0.2,
    "namecard": card("KHULDABAD", x=0.5, y=0.4, w=700, size=100, sub="Aurangzeb ki saadi qabr", bg="green"),
    "lines": [
        L("और एक मज़े की बात। जिस औरंगज़ेब पर, ये प्लान रोकने का इल्ज़ाम है, उसकी अपनी क़ब्र, महाराष्ट्र के ख़ुल्दाबाद में, बिल्कुल सादी है। ऊपर बस मिट्टी, और उस पर उगे छोटे पौधे।",
          "Aur ek maze ki baat. Jis Aurangzeb par, yeh plan rokne ka ilzaam hai, us ki apni qabr, Maharashtra ke Khuldabad mein, bilkul saadi hai. Upar bas mitti, aur us par uge chhote paude.",
          energy="calm", sfx=["pop"]),
        L("तो काला ताज, सच था या बस एक कहानी? पक्का प्रूफ़ तो नहीं मिला। लेकिन ये कहानी, ताज जितनी ही ख़ूबसूरत ज़रूर है।",
          "To kaala Taj, sach tha ya bas ek kahani? Pakka proof to nahi mila. Lekin yeh kahani, Taj jitni hi khoobsurat zaroor hai.",
          stock("Taj Mahal at night", st("yamuna", "night", taj={"x": 0.7, "y": 0.62, "w": 600, "glow": True}))),
        L("आपको क्या लगता है? कमेंट में ज़रूर बताइए।",
          "Aap ko kya lagta hai? Comment mein zaroor bataiye.",
          stock("full moon clouds night sky", st("mountains", "night")), sfx=["pop"]),
        L("और ऐसी ही अनसुनी कहानियों के लिए, इनफ़िनिट अपलिफ़्ट को सब्सक्राइब कीजिए। मिलते हैं अगली वीडियो में।",
          "Aur aisi hi ansuni kahaniyon ke liye, Infinite Uplift ko subscribe kijiye. Milte hain agli video mein.",
          st("yamuna", "dusk", taj={"x": 0.3, "y": 0.62, "w": 600, "reflect": True, "glow": True}, fx=["petals"]), energy="high", subscribe=True),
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
    "title": "Kaala Taj Mahal: Sach Ya Kahani?",
    "voice": "parler",
    "tts_speed": 1.15,
    "style": "mughal_moon",
    "region": "south_asia",
    "stock_avoid": ["fireworks", "egypt", "europe"],
    "music_mood": "raag_calm",
    "music_db": -18,
    "duck_db": -6,
    "subscribe_at": 0.5,
    "thumbnail": {"at": 0.5, "text": "KAALA TAJ MAHAL?", "tag": "SACH YA KAHANI", "size": 140,
                  "visual": {"type": "stage", "bg": "yamuna", "mood": "night", "fx": ["gold_dust"],
                             "taj": [{"x": 0.27, "y": 0.62, "w": 600, "reflect": True, "glow": True}, {"x": 0.75, "y": 0.62, "w": 600, "tone": "black", "reflect": "dark", "glow": True}]}},
    "youtube": {
        "titles": [
            "The Black Taj Mahal: Did Shah Jahan Plan a Second Taj Across the River?",
            "Kaala Taj Mahal: Sach Ya Sirf Kahani? Shah Jahan Ka Adhoora Khwab",
            "The Black Taj Mahal Myth Explained: Tavernier, Mehtab Bagh and the Dark Reflection",
        ],
        "description": "Did Shah Jahan really plan a Black Taj Mahal across the Yamuna river, joined to the white Taj by a bridge? We follow the legend from Mumtaz Mahal's death in 1631 to the one French traveller who first wrote about it, the black stones of Mehtab Bagh (the Moonlight Garden), the 1990s excavation and the 2006 pool that showed a dark reflection of the Taj.\n\nIn this video: how the Taj Mahal was built (1632-1653, 20,000+ workers, Makrana marble), the war of succession in 1658, Shah Jahan's house arrest in Agra Fort, the one thing inside the Taj that is not symmetrical, what Jean-Baptiste Tavernier actually wrote, what the Archaeological Survey of India found at Mehtab Bagh, and why most historians call the Black Taj a myth.\n\nWhere sources disagree, we show you both versions.\n\nDo you think the Black Taj was real or only a story? Tell us in the comments and subscribe to Infinite Uplift for more true stories.",
        "hashtags": ["#TajMahal", "#BlackTajMahal", "#MughalHistory", "#ShahJahan", "#History"],
        "tags": ["black taj mahal", "kaala taj mahal", "taj mahal history", "shah jahan", "mumtaz mahal", "mehtab bagh", "moonlight garden agra",
                 "tavernier black taj", "aurangzeb shah jahan agra fort", "taj mahal secrets", "taj mahal myth", "mughal history in hindi",
                 "mughal history in urdu", "taj mahal story in hindi", "taj mahal story in urdu", "agra history", "infinite uplift"],
    },
    "sources": [
        "https://en.wikipedia.org/wiki/Black_Taj_Mahal",
        "https://en.wikipedia.org/wiki/Taj_Mahal",
        "https://en.wikipedia.org/wiki/Mehtab_Bagh",
        "https://en.wikipedia.org/wiki/Mumtaz_Mahal",
        "https://en.wikipedia.org/wiki/Shah_Jahan",
        "https://en.wikipedia.org/wiki/Tomb_of_Aurangzeb",
        "https://franpritchett.com/00generallinks/tavernier/vol1_chapter07.html",
        "https://www.heritagetimes.in/?p=5725",
        "https://www.ripleys.com/stories/black-taj-mahal",
        "https://thefridaytimes.com/25-Jan-2024/restoring-the-lost-garden-of-the-taj-mahal",
        "https://easterneye.biz/incomplete-project-black-taj-mahal",
        "https://edtimes.in/?p=155905",
        "https://historyhit.com/?p=10252",
    ],
    "scenes": scenes,
}
out = f"/home/claude/infinite-uplift-studio/stories/{SLUG}"
os.makedirs(out, exist_ok=True)
json.dump(story, open(out + "/story.json", "w"), ensure_ascii=False, indent=1)
words = sum(len(l["say"].split()) for s in scenes for l in s["lines"])
print("lines", sum(len(s["lines"]) for s in scenes), "words", words, "≈ min", round(words / 175, 1))
