# AI Resume Analyzer

**Live demo:** [resume-analyzer-x8wz.onrender.com](https://resume-analyzer-x8wz.onrender.com)

**API docs:** [resume-analyzer-api-4bbu.onrender.com/docs](https://resume-analyzer-api-4bbu.onrender.com/docs)

> Hosted on Render's free plan — the first load after a period of inactivity can take 30–60 seconds to wake up.


A resume screening tool built with a **Django web app** and a **FastAPI analysis microservice**.

Upload a PDF or DOCX resume, and the app extracts the text, detects technical and soft skills from a curated skill database, and calculates a weighted **0–100 score**. Results are stored in the Django database and shown on a dashboard where you can re-analyze failures or delete resumes.

## Features

- **Resume upload** with validation — PDF and DOCX only, maximum 5 MB
- **Text extraction** — `pdfminer.six` for PDF, `python-docx` for DOCX
- **Skill detection** — keyword/regex matching against a comprehensive skills database (languages, web, databases, cloud/DevOps, data/ML, mobile, tools, soft skills)
- **Weighted scoring** — skills are weighted by demand (e.g. Python/React/AWS/Docker = 2.0, Django/FastAPI/PostgreSQL = 1.5, HTML/SQL/Git = 1.0, soft skills = 0.5) and normalized to 0–100
- **Dashboard** — all uploaded resumes, total count, average score, per-resume status and errors
- **Re-analyze** a single resume or all failed resumes
- **Delete** resumes
- **Admin panel** for bulk management
- **Django admin** at `/admin/`

## Architecture

```
Browser ──► Django (django_backend/, port 8000)
               │  ResumeUploadView validates the file and saves it
               │  requests.post(FASTAPI_SERVICE_URL + "/analyze", files=...)
               ▼
           FastAPI (fastapi_service/, port 8001)
               ├─ resume_parser.py   extract_text (pdfminer.six / python-docx)
               ├─ skill_extractor.py extract_skills
               └─ scorer.py          calculate_score
               │
               ▼  {"skills": [...], "score": 87, "message": "..."}
           Django saves skills JSON + score on the Resume record
```

## Tech stack

| Layer | Technology |
|---|---|
| Web app | Django 4.2, django-environ, django-cors-headers |
| Analysis service | FastAPI, Uvicorn, python-multipart |
| Document parsing | pdfminer.six, python-docx |
| HTTP client | requests |
| Database | SQLite (default; PostgreSQL-ready settings commented out) |
| Tooling | pytest, pytest-django, black, flake8, isort |

## Project structure

```
AI-Resume-Analyzer/
├── django_backend/
│   ├── config/                 settings, urls (/, /admin/, /resumes/)
│   ├── resumes/                Resume model, forms, views, urls, admin, templates
│   │   └── templates/          dashboard, upload and detail pages
│   ├── static/
│   └── manage.py
├── fastapi_service/
│   ├── main.py                 FastAPI app: /, /health, /analyze, /extract-text
│   ├── resume_parser.py        text extraction for PDF and DOCX
│   ├── skill_extractor.py      skill database + extraction
│   └── scorer.py               weighted scoring
├── uploads/                    uploaded resumes (MEDIA_ROOT)
└── requirements.txt
```

## Getting started

### 1. Install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start the FastAPI analysis service

```powershell
cd fastapi_service
uvicorn main:app --host 127.0.0.1 --port 8001 --reload
```

Check http://127.0.0.1:8001/health.

### 3. Start the Django app (second terminal)

```powershell
cd django_backend
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ — it redirects to the dashboard at `/resumes/`.

### 4. (Optional) Admin access

```powershell
python manage.py createsuperuser
```

Then visit http://127.0.0.1:8000/admin/.

## API reference

### FastAPI (`http://127.0.0.1:8001`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service info |
| GET | `/health` | Health check |
| POST | `/analyze` | Multipart `file` (PDF/DOCX) → `{skills, score, message}` |
| POST | `/extract-text` | Multipart `file` → raw extracted text and its length (utility) |

### Django (`http://127.0.0.1:8000`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/resumes/` | Dashboard: all resumes, total count, average score |
| POST | `/resumes/upload/` | Upload and analyze a resume |
| POST | `/resumes/reanalyze/<id>/` | Re-run analysis for one resume |
| POST | `/resumes/reanalyze-all/` | Re-run analysis for all failed resumes |
| POST | `/resumes/delete/<id>/` | Delete a resume |

## Configuration

`django_backend/config/settings.py`:

| Setting | Default | Purpose |
|---|---|---|
| `FASTAPI_SERVICE_URL` | `http://127.0.0.1:8001` | URL of the analysis microservice |
| `MAX_UPLOAD_SIZE` | `5242880` (5 MB) | Upload size limit |
| `ALLOWED_RESUME_TYPES` | PDF, DOCX MIME types | Accepted content types |
| `MEDIA_ROOT` | `<project>/uploads` | Where uploaded resumes are stored |

## Notes

- `fastapi_service/` uses flat imports (`from resume_parser import ...`), so start Uvicorn from inside that directory.
- Uploaded files are saved under `uploads/`; before running in production, move `MEDIA_ROOT` out of the repository and keep `db.sqlite3` out of version control.
- Scoring is heuristic (weighted skill counts), not ML-based — easy to extend in `scorer.py`.
