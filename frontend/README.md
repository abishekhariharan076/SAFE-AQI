# Air Quality Dashboard - React Frontend

A responsive dashboard for real-time air quality monitoring built with React, Vite, and Tailwind CSS.

## Features

- **Real-time AQI Display**: Current air quality index with color-coded categories
- **Health Risk Assessment**: Detailed health recommendations based on AQI levels
- **Historical Trends**: Interactive charts showing AQI patterns over time
- **Multi-location Support**: Monitor multiple non-metropolitan regions
- **Analytics**: Pollutant breakdown, category distribution, weekly trends
- **Settings**: Notification preferences, location management, filtration control

## Tech Stack

- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Routing**: React Router v6
- **Icons**: Lucide React

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn
- Backend API running (see `/backend` folder)

### Installation

```bash
# Install dependencies
npm install

# Copy environment variables
cp .env.example .env

# Start development server
npm run dev

# Open http://localhost:5173
```

### Build for Production

```bash
# Build optimized production bundle
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
src/
├── api/              # API client and services
│   ├── axios.js      # Axios configuration
│   └── aqi.js        # AQI API endpoints
├── components/       # Reusable UI components
│   ├── Layout.jsx    # Main app layout with navigation
│   ├── AQICard.jsx   # AQI display card
│   ├── HealthRiskCard.jsx
│   ├── StatCard.jsx
│   ├── LoadingSpinner.jsx
│   └── AQITrendChart.jsx
├── pages/            # Page components
│   ├── Dashboard.jsx
│   ├── Locations.jsx
│   ├── Analytics.jsx
│   └── Settings.jsx
├── utils/            # Utility functions
│   └── helpers.js    # AQI formatting, colors, etc.
├── App.jsx           # Main app component
├── main.jsx          # Entry point
└── index.css         # Global styles
```

## API Integration

The frontend connects to the FastAPI backend via the API client in `src/api/aqi.js`.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/aqi/current` | GET | Current AQI data |
| `/api/v1/aqi/historical` | GET | Historical data |
| `/api/v1/aqi/prediction` | GET | AQI prediction |
| `/api/v1/aqi/stats` | GET | Statistics |
| `/api/v1/aqi/health-risk` | GET | Health assessment |
| `/api/v1/aqi/refresh` | POST | Trigger data refresh |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API URL | `http://localhost:8000` |

## Deployment

### Vercel (Recommended)

1. Push code to GitHub
2. Import project in Vercel
3. Set environment variable `VITE_API_URL` to production backend URL
4. Deploy

### Manual

```bash
npm run build
# Deploy contents of /dist to your hosting provider
```

## Demo Mode

When the backend is not available, the dashboard displays sample data for demonstration purposes. Connect to a running backend instance to see real-time data.
