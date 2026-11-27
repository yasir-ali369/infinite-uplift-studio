"""Make short voice samples so the owner can pick the most natural voice.
Usage: python -m studio.voice_samples  -> output/voice-samples/*.mp3"""
import asyncio
import os

import edge_tts

TEXT = ("सोचिए, एक ऐसा देश जो सुबह बना और शाम तक उस पर हमला हो गया। "
        "ये कोई फ़िल्म की स्टोरी नहीं है, ये सच में हुआ था। "
        "तो आख़िर ये हुआ कैसे? और इसके पीछे असली प्लान किसका था? चलिए, शुरू करते हैं।")

VOICES = [
    "hi-IN-MadhurNeural", "hi-IN-SwaraNeural", "ur-PK-AsadNeural", "ur-PK-UzmaNeural",
    "ur-IN-SalmanNeural", "ur-IN-GulNeural",
    "en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural",
    "en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural",
]


async def one(voice, rate, path):
    await edge_tts.Communicate(TEXT, voice, rate=rate).save(path)


def main():
    out = os.path.join("output", "voice-samples")
    os.makedirs(out, exist_ok=True)
    for v in VOICES:
        for rate in ("+25%", "+10%"):
            path = os.path.join(out, f"{v}_{rate.replace('+', 'speed')}.mp3")
            try:
                asyncio.run(one(v, rate, path))
                print("ok", path)
            except Exception as e:
                print("skip", v, rate, e)
                if os.path.exists(path):
                    os.remove(path)


if __name__ == "__main__":
    main()
