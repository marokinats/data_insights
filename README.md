# Data Insights

A web-based application for processing time-series data from CSV files, performing statistical analysis, generating interactive visualizations, and AI-powered production insights.

## Screenshots

![Upload File](docs/screenshots/upload_file.png)
![Chart view](docs/screenshots/chart_view.png)
![AI Insights panel](docs/screenshots/ai_insights.png)

## Features

- CSV file upload and processing
- Time-series data analysis
- Statistical calculations (P10, P50, P90)
- Interactive charts (line and cumulative)
- Customizable visualizations
- Export to PDF, PNG, and CSV
- **AI production analysis** — LLM-generated interpretation of well data via Groq

## Project Structure

```bash
data_insights/
├── backend/ # Python FastAPI backend
├── frontend/ # React TypeScript frontend
├── docs/ # Documentation
├── .github/ # GitHub Actions workflows
└── docker-compose.yml
```

## Tech Stack

### Backend

- Python 3.11+
- FastAPI
- Pandas & NumPy
- Plotly
- SQLAlchemy + PostgreSQL
- Groq SDK (LLM integration)

### Frontend

- React 18+ with TypeScript
- Vite
- Plotly.js
- Ant Design

## Prerequisites

- Python 3.11+
- Node.js 18+
- Poetry
- PostgreSQL 14+

## Quick Start

### Backend

```bash
cd backend
poetry install

# Copy and fill in your credentials
cp .env.example .env

# Apply DB migrations
poetry run alembic upgrade head

poetry run uvicorn app.main:app --reload
```

API will be available at http://localhost:8000\
API docs at http://localhost:8000/api/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at http://localhost:5173

## Testing

### Backend

```bash
cd backend
poetry run pytest
poetry run pytest --cov=app
```

### Frontend

```bash
cd frontend
npm test
```

## Documentation

See docs/ for detailed documentation.

## License

MIT

## Authors

Tania Marokina 💅
