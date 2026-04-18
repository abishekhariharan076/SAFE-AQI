# FastAPI Backend - Air Quality System

Backend service for IQAir-integrated Automated Air Quality Alert & Filtration System.

## Setup

1. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables (copy `.env.example` to `.env`):
```bash
cp .env.example .env
```

4. Run development server:
```bash
uvicorn app.main:app --reload
```

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration and environment variables
│   ├── database.py          # Database connection (Supabase)
│   ├── models/              # SQLAlchemy/Pydantic models
│   │   ├── __init__.py
│   │   └── aqi.py           # AQI data models
│   ├── schemas/             # Pydantic schemas for validation
│   │   ├── __init__.py
│   │   └── aqi.py           # AQI request/response schemas
│   ├── api/                 # API routes
│   │   ├── __init__.py
│   │   ├── routes.py        # Main API endpoints
│   │   └── deps.py          # Dependencies
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── iqair.py         # IQAir API integration
│   │   └── aqi.py           # AQI processing logic
│   └── utils/               # Utility functions
│       ├── __init__.py
│       └── helpers.py
├── tests/                   # Test files
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── .gitignore
```
