# 🧠  Daily Impressions AI

AI-powered Lemma SDK ad log analyzer that delivers daily impression analytics per device using machine learning algorithms.

## ML Algorithms

| Algorithm                   | Purpose                                                |
| --------------------------- | ------------------------------------------------------ |
| **Isolation Forest**        | Anomaly detection on hourly impression counts          |
| **KMeans Clustering**       | Classify hours into High / Medium / Low activity tiers |
| **Linear Regression + EMA** | Trend analysis + next-day forecasting                  |
| **HHI Index**               | Creative concentration measurement                     |

## Project Structure

```
AI-Agent/
├── lemma_ai/                  # Python package
│   ├── __init__.py            # Package metadata
│   ├── config.py              # Centralised configuration
│   ├── models.py              # Data models (Impression, DayReport)
│   ├── parser.py              # Lemma SDK log parser
│   ├── ml_engine.py           # ML algorithms
│   ├── analyzer.py            # Analysis pipeline
│   ├── cli.py                 # CLI reporter
│   ├── app.py                 # Flask app factory
│   ├── templates/             # HTML templates
│   └── static/                # CSS + JS assets
├── run.py                     # Dev entry point
├── wsgi.py                    # Production WSGI entry point
├── requirements.txt           # Python dependencies
├── setup.py                   # Package installer
├── Dockerfile                 # Container image
├── docker-compose.yml         # Container orchestration
├── Makefile                   # Common commands
├── .env                       # Environment variables
└── .gitignore
```

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment & install
make install

# Or manually:
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Web UI (Development)

```bash
make run
# → http://localhost:5000
```

### 3. Run CLI Mode

```bash
make cli FILE=LemmaAdLog.txt
```

### 4. Run in Production (Gunicorn)

```bash
make production
# → Gunicorn with 4 workers on port 5000
```

### 5. Run with Docker

```bash
make docker
# → Builds image and starts container
```

## Configuration

All settings are managed via environment variables (see `.env`):

| Variable        | Default   | Description                |
| --------------- | --------- | -------------------------- |
| `FLASK_HOST`    | `0.0.0.0` | Bind address               |
| `FLASK_PORT`    | `5000`    | Port number                |
| `FLASK_DEBUG`   | `0`       | Debug mode (1 = on)        |
| `MAX_UPLOAD_MB` | `200`     | Max upload file size in MB |
| `LOG_LEVEL`     | `INFO`    | Logging level              |
| `SECRET_KEY`    | (dev key) | Flask secret key           |

## API Endpoints

| Method | Endpoint   | Description               |
| ------ | ---------- | ------------------------- |
| `GET`  | `/`        | Web UI dashboard          |
| `GET`  | `/health`  | Health check              |
| `POST` | `/analyze` | Upload & analyze log file |
