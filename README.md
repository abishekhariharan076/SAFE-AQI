# IQAir-Integrated Automated Air Quality Alert & Filtration System

A smart environmental solution that continuously monitors real-time outdoor air quality using IQAir API data and applies AI/ML models to predict short-term AQI trends.

## 🎯 Project Overview

This system transforms air quality management from **reactive** to **proactive** by:
- Continuously monitoring real-time outdoor AQI via IQAir API
- Predicting short-term AQI trends (6-12 hours ahead) using ML models
- Dynamically adjusting indoor air filtration levels automatically
- Sending timely alerts through multiple channels

**Target environments:** Schools, offices, and hospitals in non-metropolitan regions with limited monitoring infrastructure.

---

## 📁 Project Structure

```
air-quality-system/
├── backend/                 # FastAPI backend service (Port 8000)
│   ├── app/
│   │   ├── api/            # REST API routes
│   │   ├── models/         # Data models
│   │   ├── schemas/        # Pydantic validation schemas
│   │   ├── services/       # Business logic (IQAir, AQI, ML)
│   │   ├── utils/          # Helper functions
│   │   ├── config.py       # Configuration management
│   │   ├── database.py     # Supabase connection
│   │   └── main.py         # FastAPI application
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/               # React + Vite dashboard (Port 5173)
│   ├── src/
│   │   ├── api/            # API client
│   │   ├── components/     # Reusable UI components
│   │   ├── pages/          # Dashboard, Locations, Analytics, Settings
│   │   └── utils/          # Helper functions
│   ├── package.json
│   └── README.md
│
├── ml-service/            # ML prediction models (Phase 3)
│   ├── models/             # LSTM, Random Forest, Linear Regression
│   ├── preprocessing/      # Data loading & feature engineering
│   ├── training/           # Training pipeline
│   ├── prediction/         # Real-time prediction service
│   └── README.md
│
├── alert-service/         # Java Spring Boot alert system (Port 8081)
│   ├── src/main/java/...
│   │   ├── controller/     # REST controllers
│   │   ├── service/        # Alert, Notification, Filtration services
│   │   ├── model/          # Domain models
│   │   └── dto/            # Request/Response DTOs
│   ├── pom.xml
│   └── README.md
│
└── docs/                  # Documentation
```

---

## 🚀 Development Phases

| Phase | Status | Description |
|-------|--------|-------------|
| **Phase 1** | ✅ Complete | Backend setup & IQAir API integration |
| **Phase 2** | ✅ Complete | Dashboard development & visualization |
| **Phase 3** | ✅ Complete | AI/ML-based AQI prediction system |
| **Phase 4** | ✅ Complete | Alert system & automated filtration control |
| **Phase 5** | ⚪ Pending | Analytics, optimization & testing |
| **Phase 6** | ⚪ Pending | Deployment & final integration |

---

## 🛠️ Tech Stack

### Backend (Phase 1) ✅
| Component | Technology |
|-----------|------------|
| Framework | FastAPI |
| Database | Supabase (PostgreSQL) |
| API | IQAir API |
| Deployment | Render |

### Frontend (Phase 2) ✅
| Component | Technology |
|-----------|------------|
| Framework | React 18 + Vite |
| Styling | Tailwind CSS |
| Charts | Recharts |
| HTTP | Axios |
| Deployment | Vercel |

### ML Service (Phase 3) ✅
| Component | Technology |
|-----------|------------|
| Models | LSTM, Random Forest, Linear Regression |
| Libraries | TensorFlow, scikit-learn, pandas |
| Features | Lag features, rolling stats, time encoding |

### Alert Service (Phase 4) ✅
| Component | Technology |
|-----------|------------|
| Framework | Java 17 + Spring Boot 3.2 |
| Notifications | Email, Push, Telegram |
| Scheduling | Spring Scheduler |
| Filtration | Auto-adjustment based on AQI |

---

## 🏃 Getting Started

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit with your IQAir API key and Supabase credentials

# Run server
uvicorn app.main:app --reload
```

Access API docs at: http://localhost:8000/api/docs

---

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
copy .env.example .env

# Run dev server
npm run dev
```

Access dashboard at: http://localhost:5173

---

### 3. ML Service (Optional - for predictions)

```bash
cd ml-service

# Install dependencies
pip install -r requirements.txt

# Train models (requires data in Supabase)
python training/train.py

# Test predictions
python prediction/predictor.py
```

---

### 4. Alert Service (Optional - for notifications)

```bash
cd alert-service

# Build with Maven
mvn clean package

# Run service
java -jar target/alert-service-1.0.0.jar
```

Access at: http://localhost:8081/health

---

## 📊 API Endpoints

### Backend API (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/aqi/current` | GET | Current AQI data |
| `/api/v1/aqi/historical` | GET | Historical AQI |
| `/api/v1/aqi/prediction` | GET | ML-based prediction |
| `/api/v1/aqi/stats` | GET | Statistics |
| `/api/v1/aqi/health-risk` | GET | Health assessment |
| `/api/v1/aqi/refresh` | POST | Trigger data refresh |

### Alert Service API (Port 8081)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Service health |
| `/api/alerts/evaluate` | POST | Evaluate & trigger alerts |
| `/api/alerts` | GET | Get all alerts |
| `/api/alerts/active` | GET | Active alerts |
| `/api/alerts/{id}/acknowledge` | POST | Acknowledge alert |
| `/api/filtration/status` | GET | Filtration status |
| `/api/filtration/manual` | POST | Manual filtration control |

---

## 🔧 Configuration

### Environment Variables

**Backend (.env):**
```env
IQAIR_API_KEY=your_api_key
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
DEBUG=true
```

**Frontend (.env):**
```env
VITE_API_URL=http://localhost:8000
```

**Alert Service (application.properties):**
```properties
server.port=8081
backend.api.url=http://localhost:8000
notification.email.enabled=true
notification.telegram.enabled=true
filtration.auto.enabled=true
```

---

## 📈 System Architecture

```
┌─────────────────┐     ┌──────────────────┐
│   IQAir API     │────▶│  FastAPI Backend │
└─────────────────┘     └────────┬─────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
                    ▼            ▼            ▼
            ┌───────────────┐ ┌──────────┐ ┌─────────────┐
            │   Supabase    │ │   ML     │ │   Alert     │
            │  (PostgreSQL) │ │ Service  │ │  Service    │
            └───────────────┘ └──────────┘ └─────────────┘
                    │                              │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                          ┌─────────────────┐
                          │  React Dashboard│
                          └─────────────────┘
```

---

## 📝 License

MIT License

---

## 👥 Contributing

This is an educational/project repository. Feel free to fork and adapt for your needs.
