# Flat Searcher

A web tool to search for flats across multiple Russian realty sites (Cian, Avito, Yandex.Realty), aggregate results, rank them based on your preferences, and export to Google Sheets.

## Features

- 🔍 **Multi-site search**: Search Cian, Avito, and Yandex.Realty simultaneously
- 🍪 **Cookie-based auth**: Use your logged-in sessions from each site
- ⚖️ **Custom ranking**: Prioritize by price, area, metro distance, floor, and more
- 📊 **Google Sheets export**: Export results with one click via OAuth
- 🐳 **Docker ready**: Run with a single command

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Google Cloud project with Sheets API enabled (for export feature)

### 1. Clone and configure

```bash
git clone <repo-url>
cd flat-searcher

# Copy environment template
cp .env.example .env

# Edit .env and add your Google OAuth credentials (optional, for Sheets export)
```

### 2. Start with Docker

```bash
docker-compose up --build
```

The app will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 3. Configure site cookies

1. Go to **Settings** in the web UI
2. For each site (Cian, Avito, Yandex.Realty):
   - Log in to the site in your browser
   - Use a browser extension like "EditThisCookie" to export cookies as JSON
   - Paste the JSON in the settings

### 4. Search!

1. Go to the **Search** page
2. Set your criteria (price, rooms, area, etc.)
3. Adjust ranking weights
4. Click "Search Flats"
5. View results and optionally export to Google Sheets

## Development

### Backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                          │
│  - Search criteria form                                          │
│  - Cookie management per site                                    │
│  - Results table with ranking                                    │
│  - Google Sheets export                                          │
└─────────────────────────────────────────────────────────────────┘
                              │ HTTP API
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Backend (FastAPI)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Orchestrator│─▶│ Scrapers    │─▶│ Google Sheets Exporter  │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
│         │               │                                        │
│         │    ┌──────────┴──────────┐                            │
│         │    ▼          ▼          ▼                            │
│         │  Cian      Avito    Yandex.Realty                     │
│         │                                                        │
│         ▼                                                        │
│  ┌─────────────┐                                                │
│  │ Ranker      │                                                │
│  └─────────────┘                                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                        ┌──────────┐
                        │ SQLite   │
                        └──────────┘
```

## Tech Stack

- **Frontend**: React, TypeScript, Vite, TailwindCSS, React Query
- **Backend**: Python, FastAPI, SQLAlchemy, Playwright
- **Database**: SQLite
- **Deployment**: Docker, Docker Compose

## Google Sheets Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the Google Sheets API and Google Drive API
4. Create OAuth 2.0 credentials (Web application)
5. Add `http://localhost:8000/api/sheets/callback` as authorized redirect URI
6. Copy Client ID and Client Secret to your `.env` file

## License

MIT
