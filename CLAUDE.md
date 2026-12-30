# Flat Searcher

A web tool to search for flats across multiple Russian realty sites, aggregate results, rank them, and export to Google Sheets.

## Tech Stack

- **Frontend**: React + TypeScript + Vite
- **Backend**: Python 3.12 + FastAPI
- **Database**: SQLite (SQLAlchemy + Alembic)
- **Scraping**: Playwright (async)
- **Deployment**: Docker + Docker Compose
- **Google Sheets**: OAuth 2.0 (gspread + google-auth-oauthlib)

## Project Structure

```
flat-searcher/
├── backend/          # FastAPI application
├── frontend/         # React application
├── data/             # SQLite database (Docker volume)
```

## Development Commands

### Backend
```bash
cd backend
uv sync                           # Install dependencies
uv run alembic upgrade head       # Run migrations
uv run uvicorn app.main:app --reload  # Start dev server
```

### Frontend
```bash
cd frontend
npm install                       # Install dependencies
npm run dev                       # Start dev server
```

### Docker
```bash
docker-compose up --build         # Start all services
docker-compose down               # Stop all services
```

## Supported Realty Sites

- Cian (cian.ru)
- Avito (avito.ru)
- Yandex.Realty (realty.yandex.ru)

## Architecture Notes

- Each scraper implements a common interface (`BaseScraper`)
- All sites require user cookies for authentication
- Search runs scrapers in parallel using asyncio
- Results are normalized to a unified `Flat` model
- Ranking uses weighted scoring based on user-defined criteria
