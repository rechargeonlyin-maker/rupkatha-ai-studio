# Rupkatha AI Studio

Mobile-first Flask web app scaffold for:
- Separate Character Library / Identity Setup
- Per-character identity-lock prompt
- Up to 8 reference images per saved character
- Video Studio: choose a saved character OR upload one image
- Reference video upload
- SQLite persistence for profiles

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000

## Deploy
Push the project to GitHub and create a Render Web Service:
- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 180`

**Important free-host limitation:** Render free instances have ephemeral storage and may sleep. SQLite and uploaded files in this starter are not durable on ephemeral hosting. For persistent production use, attach a persistent disk or use managed database + object storage. Free hosting does not guarantee enough storage/bandwidth for videos.

## AI video generation status
The upload endpoint is wired, but it deliberately does NOT pretend to generate a video. Add a real provider integration in `/api/generate` after selecting a vendor that supports image-to-video character replacement / motion transfer. Keep the API key server-side as an environment variable. Provider API pricing, access, input limits and output quality must be verified before enabling generation. No API key is included.

Only upload content you own or have permission to use, and do not use the system to impersonate someone without consent.
