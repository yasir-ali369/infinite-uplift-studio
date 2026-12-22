# Voice kit: Aman / Rohit in any repo
The voice itself is NOT stored on GitHub. It is the Hugging Face model `ai4bharat/indic-parler-tts` + a caption that names the speaker.
1. Copy `parler_voice.py` into the other repo (import `speak`), and `voice.yml` into `.github/workflows/` if it needs its own voice job.
2. The owner adds the secret `HF_TOKEN` in that repo (Settings -> Secrets and variables -> Actions). Secrets are never shared between repos.
3. Private repos use the account's GitHub Actions minutes; public repos run free.
Not yet run end to end as a kit (Actions were blocked by billing on 2026-12-22); the model calls are the same as `studio/audio.py`.
