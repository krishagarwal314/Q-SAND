# Q-SAND

Q-SAND is a full-stack network intrusion detection project built for IoT and edge environments. It combines a FastAPI backend, a React/TypeScript frontend, XGBoost-based anomaly classification, a QTTA dynamic thresholding layer, and SHAP-based explainability.

![Q-SAND architecture](images/q_sand_architecture_diagram.svg)

## Repository Layout

This repository keeps the original extracted project folder names:

- `NIS-be 2/NIS-be/` - FastAPI backend, ML pipeline, tests, and router modules
- `NIS-fe/NIS-fe/` - React 19 + TypeScript + Vite frontend dashboard
- `images/` - architecture and UI screenshots referenced by the report
- `Q-SAND_Project_Report.md` - project report and implementation write-up

## Core Capabilities

- Dataset upload and directory-based loading for network traffic CSV files
- Model training for anomaly detection with XGBoost and class rebalancing
- QTTA-based dynamic thresholding for live detection
- Explainability workflows powered by SHAP
- Simulation and alert-oriented dashboard views in the frontend

## Backend API

The FastAPI app exposes these main endpoints under `/api`:

- `POST /upload`
- `POST /load_directory`
- `POST /train`
- `POST /predict`
- `POST /explain`
- `POST /simulate`
- `GET /health`

Backend entry point: `NIS-be 2/NIS-be/main.py`

## Local Development

### Backend

```bash
cd "NIS-be 2/NIS-be"
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd "NIS-fe/NIS-fe"
npm install
npm run dev
```

The frontend is configured to call the backend at `http://localhost:8000/api`.

## Notes

- Local datasets, trained model artifacts, virtual environments, and `node_modules` are intentionally excluded from git.
- The backend and frontend directories were originally extracted from separate archives, so their folder names are preserved as-is in this repository.
