# ⚽ Let's Play

Find people to play and train with, on a map of Poland. 🗺️

> 🚧 Work in progress, preparing for first user tests.

## ✨ Features

- 📍 Interactive map with activity pins
- 🏐 Create activities with date, level, price and player limit
- 🙋 Join, leave or cancel
- 🔎 Filter by sport, level, price and date
- ⚡ Live updates via WebSocket
- 📜 History of past activities
- 🔐 Secure accounts: hashed passwords, CSRF protection, login rate limiting, audit log

## 🛠️ Tech stack

Python · FastAPI · SQLAlchemy · Alembic · SQLite · Jinja2 · Leaflet / OpenStreetMap

## 🚀 Getting started (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "import secrets; open('.env','w').write('SECRET_KEY='+secrets.token_urlsafe(48)+'\nCOOKIE_SECURE=0\nSEED_DEMO=1\n')"
python -m alembic upgrade head
uvicorn main:app --reload
```

Open http://127.0.0.1:8000 🎉

## 🧭 Roadmap

- [ ] 💬 Chat with organizers
- [ ] ⭐ Organizer ratings
- [ ] 🤖 AI squad finder and listing moderation
- [ ] 🐘 PostgreSQL and public deploy

## 📄 License

See [LICENSE](LICENSE).
