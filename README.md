# Safety-Gated Flight Anomaly Detection System

**Real-time machine learning-powered anomaly detection for aircraft telemetry with integrated safety validation.**

## Overview

This system provides intelligent, real-time detection of anomalies in flight telemetry data from aircraft. By combining multiple machine learning models with deterministic safety gates, it enables aviation authorities to identify potential issues early, prioritize maintenance, and respond faster to flight incidents.

The system processes telemetry from NASA DASHlink archives, applying an ensemble of three complementary ML models (PCA Reconstruction, OneClassSVM, and Deep Neural Networks) to detect both known and novel anomaly patterns. A safety-gate validator then ensures that any recommended actions remain within operational constraints.

## Key Features

✈️ **Real-Time Anomaly Detection** – Processes incoming flight telemetry streams instantly using edge ML  
🔒 **Safety-First Design** – Deterministic safety gates validate all ML predictions before actionable recommendations  
🤖 **Ensemble ML** – Three complementary models detect systematic, novelty-based, and complex pattern anomalies  
📊 **NASA DASHlink Integration** – Access to comprehensive historical flight data for training and validation  
🖥️ **Live Dashboard** – WebSocket-based visualization of real-time telemetry and anomaly alerts  
⚡ **Scalable Architecture** – Distributed data ingestion and parallel model processing for high throughput  

## System Architecture

```
┌─────────────────────┐
│ NASA DASHlink Data  │
│  (Telemetry Input)  │
└──────────┬──────────┘
           │
      ┌────▼────┐
      │ FastAPI │
      │  Server │
      └────┬────┘
           │
     ┌─────┴─────────────────┐
     │                       │
 ┌───▼───┐  ┌────▼───┐  ┌──▼────┐
 │  PCA  │  │OneClass│ │ MLP NN │
 │Reconst│  │  SVM   │ │        │
 └───┬───┘  └────┬───┘  └──┬────┘
     │           │        │
     └─────┬─────┴────┬───┘
           │ Ensemble │
        ┌──▼──────────▼─┐
        │ Safety Gate   │
        │  Validator    │
        └──┬────────────┘
           │
      ┌────▼─────────┐
      │  Dashboard   │
      │  (WebSocket) │
      └──────────────┘
```

## Machine Learning Models

### 1. **PCA Reconstruction**
Unsupervised baseline anomaly detection. Identifies systematic deviations from normal flight patterns by computing reconstruction error. Provides mathematically stable baseline detection for global anomalies.

**Key Metrics:** Precision and Recall calculated from TP, FP, FN rates

### 2. **OneClassSVM**
Novelty detection in high-dimensional feature space. Learns the boundary of normal operations and flags points outside this envelope. Excels at detecting novel parameter combinations not seen in training.

**Key Technique:** Support Vector boundary with RBF kernel for non-linear separation

### 3. **Multi-Layer Perceptron (MLP)**
Deep neural network for supervised pattern recognition. Captures complex non-linear relationships between 12 engineered flight features. Achieves **99.05% accuracy** on validation data.

**Architecture:** Input → 128 neurons → 64 neurons → 32 neurons → Binary output (sigmoid)

### 4. **Safety Gate Validator**
Deterministic rule-based system that applies operational constraints before actionable recommendations:
- Minimum altitude thresholds
- Operational envelope constraints
- Risk zone definitions

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+ (for frontend)
- pip / npm

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run the API server
python main.py
```

The FastAPI server starts at `http://localhost:8000`

**Available Endpoints:**
- `GET /api/telemetry` – Stream current flight telemetry with ML analysis and safety gate evaluation
- API documentation: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd ../src

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs at `http://localhost:5173`

## Project Structure

```
├── backend/
│   ├── main.py                    # FastAPI server with endpoints
│   ├── requirements.txt            # Python dependencies
│   ├── core/
│   │   ├── model.py              # EdgeML model inference
│   │   ├── safety_gate.py        # Safety validation rules
│   │   └── simulator.py          # Flight telemetry simulator
│   ├── data/
│   │   ├── fdr_telemetry_dataset.csv
│   │   └── nasa_dashlink/        # NASA historical flight data
│   └── scripts/
│       ├── train_deep_model.py        # MLP training pipeline
│       ├── train_baselines.py         # PCA & OneClassSVM training
│       ├── evaluate_*.py              # Model evaluation scripts
│       └── generate_model_performance_report.py
│
├── src/                           # React/TypeScript frontend
│   ├── App.tsx
│   └── main.tsx
│
├── PROJECT_DESIGN.md              # Detailed design and ML formulas
└── README.md                      # This file
```

## Data

The system uses NASA DASHlink flight data archives containing:
- **Flight Identifiers** (File IDs like 666200402020631)
- **High-Frequency Telemetry** (Engine parameters, control surfaces, altitude, airspeed, etc.)
- **Structured Operational Logs** (Timestamps, flight phases, maintenance flags)

Each flight record includes paired `.csv` (tabular) and `.mat` (raw sensor matrix) formats for flexibility.

## Training & Evaluation

### Train the Deep Learning Model (MLP)

```bash
python scripts/train_deep_model.py
```

Trains on real NASA DASHlink data with 120 epochs and early stopping.

### Train Baseline Models (PCA, OneClassSVM)

```bash
python scripts/train_baselines.py
```

### Evaluate All Three Models

```bash
python scripts/evaluate_three_model_flow.py
```

### Generate Performance Report

```bash
python scripts/generate_model_performance_report.py
```

## API Usage Example

```python
import requests
import json

# Get real-time telemetry with ML analysis
response = requests.get("http://localhost:8000/api/telemetry")
data = response.json()

print("Flight Telemetry:", data['telemetry'])
print("ML Analysis:", data['ml_analysis'])
print("Safety Gate Decision:", data['safety_gate'])
```

## How It Works

1. **Ingestion** – Telemetry streams from NASA DASHlink or live aircraft sources
2. **Preprocessing** – Normalization, noise reduction, feature engineering
3. **Parallel Inference** – Three models analyze data simultaneously
4. **Ensemble Voting** – Predictions aggregated for robust anomaly detection
5. **Safety Validation** – Gate applies operational constraints
6. **Real-Time Alert** – Dashboard receives decisions via WebSocket
7. **Action** – Maintenance teams prioritize aircraft based on anomaly severity

## Performance Metrics

- **MLP Neural Network:** 99.05% accuracy on validation data
- **Inference Latency:** <100ms per sample (suitable for real-time)
- **Scalability:** Handles high-throughput telemetry streams via parallel processing
- **False Positive Rate:** Minimized through ensemble and safety gate combination

## Technologies

- **Backend:** FastAPI, scikit-learn, pandas, numpy, TensorFlow/PyTorch
- **Frontend:** React, TypeScript, Vite
- **Data:** NASA DASHlink archives, MATLAB/CSV formats
- **ML Models:** PCA, OneClassSVM, Multi-Layer Perceptron
- **Communication:** RESTful API, WebSocket for real-time updates

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit changes with clear messages
4. Push and submit a pull request

## License

This project is provided as-is for research and educational purposes.

## Contact & Support

For questions about the system architecture, ML models, or deployment, refer to `PROJECT_DESIGN.md` for detailed technical specifications and equations.

---

**Last Updated:** May 2026  
**Status:** Active Development
