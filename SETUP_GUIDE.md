# Flight Anomaly Detection System - Setup & Deployment Guide

## Quick Start

### Using Docker (Recommended)

```bash
docker-compose up -d
# API: http://localhost:8000
# Frontend: http://localhost:3000
```

### Manual Setup

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start server (development)
python main.py

# For production with Gunicorn:
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

#### Frontend

```bash
cd src
npm install
npm run dev
```

## Environment Variables

Create `.env` file in backend/:

```
API_PORT=8000
LOG_LEVEL=INFO
MODEL_PATH=./models/
DATA_PATH=./data/
```

## Database & Data Setup

```bash
# Generate synthetic training data
python scripts/generate_issue_anomaly_test_data.py

# Download NASA DASHlink data
bash scripts/download_nasa_data.sh

# Process raw data
python scripts/process_nasa_data.py
```

## Testing

```bash
# Run evaluation tests
python scripts/evaluate_three_model_flow.py

# Generate performance metrics
python scripts/generate_model_performance_report.py
```

## Deployment Checklist

- [ ] All tests passing
- [ ] Environment variables set
- [ ] Models trained and saved
- [ ] CORS configured correctly
- [ ] API documentation generated
- [ ] Frontend build optimized
- [ ] Monitoring/logging configured
- [ ] Security review completed

## Troubleshooting

**Issue: Models not loading**
```bash
python scripts/train_deep_model.py
python scripts/train_baselines.py
```

**Issue: Port already in use**
```bash
# Find and kill process on port 8000
lsof -i :8000
kill -9 <PID>
```

**Issue: Frontend can't reach backend**
- Check CORS settings in `backend/main.py`
- Verify API URL in frontend config
- Ensure backend is running

---

For more details, see `PROJECT_DESIGN.md`
