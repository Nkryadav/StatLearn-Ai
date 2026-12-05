# StatLearn AI

An AI-powered learning, competency gap analysis, and assessment platform built with Django for India's Official Statistical System, featuring Google Gemini AI integration, LangChain + FAISS RAG document Q&A, and a static iGOT Karmayogi catalog adapter.

## Project Structure

```
DjangoProject/
├── statlearn_ai/           # Project settings, root URLs, WSGI/ASGI
├── accounts/               # Custom User, Department, UserProfile, RBAC dashboards, sample loader
├── competencies/           # 12 statistical competencies, assessments, gap analysis
├── learning/               # Courses, enrollments, recommendations, weekly roadmap
├── assessments/            # AI Quiz Generator, trainer review/edit/publish, quiz attempts
├── ai_engine/              # Google Gemini service (google-genai) & LangChain+FAISS RAG
├── documents/              # PDF (PyMuPDF), DOCX, PPTX, TXT upload & text extraction
├── chatbot/                # RAG-enabled AI Learning Assistant
├── igot_integration/       # Modular iGOT Karmayogi adapter & 12-course static catalog
├── analytics/              # Learner & Admin Chart.js analytics dashboards
├── templates/              # Bootstrap 5 responsive UI templates
├── static/                 # CSS & JavaScript assets
├── media/                  # Uploaded documents, avatars, FAISS indexes
├── requirements.txt
├── .env.example
└── manage.py
```

## Installation & Setup

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment variables
copy .env.example .env
# Set GEMINI_API_KEY in .env (leaves AI_DEMO_MODE=False when key is set)

# 3. Apply migrations & load sample data
python manage.py makemigrations
python manage.py migrate
python manage.py load_sample_data

# 4. Run development server
python manage.py runserver
```

## Demo Credentials

- **Admin**: `admin` / `admin123`
- **Trainer**: `trainer1` / `trainer123`
- **Learner**: `learner1` / `learner123`

## Testing

```powershell
python manage.py check
python test_routes.py
```
