# 🌞 ImReady - Instant Solar Estimation Tool

<div align="center">

![ImReady Logo](frontend/public/favicon.svg)

**Upload your electricity bill → Get solar recommendations in 60 seconds**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2-blue.svg)](https://react.dev)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 📋 Overview

ImReady is an AI-powered solar estimation tool that helps businesses and facilities managers quickly assess their solar potential. Simply upload an electricity bill or enter consumption data manually to receive:

- ☀️ **Recommended Solar Capacity** (kWp)
- ⚡ **Annual Energy Generation** (kWh)
- 💰 **Cost Savings Analysis** (ROI, Payback, NPV)
- 🌍 **Environmental Impact** (CO₂ reduction)
- 📄 **Professional PDF Report**

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
cd powersage

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/docs
```

### Option 2: Local Development

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Train the ML model (first time only)
cd ../model_training
python train_model.py --synthetic --output ../backend/models

# Start the server
cd ../backend
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 🏗️ Project Structure

```
powersage/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Configuration
│   │   ├── models/         # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   │   ├── ocr_service.py
│   │   │   ├── solar_calculator.py
│   │   │   ├── ml_predictor.py
│   │   │   └── report_generator.py
│   │   └── main.py         # FastAPI app
│   ├── models/             # ML model files
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/               # React + Vite Frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API client
│   │   └── App.jsx
│   ├── Dockerfile
│   └── package.json
│
├── model_training/         # ML Training Pipeline
│   ├── train_model.py
│   ├── evaluate_model.py
│   └── README.md
│
├── docker-compose.yml
└── README.md
```

## 📊 Features

### 🔍 Bill Processing
- **OCR Extraction**: Supports PDF, JPG, PNG electricity bills
- **Multi-utility Support**: MSEDCL, Tata Power, BSES, BESCOM, TNEB, and more
- **Smart Parsing**: Extracts consumption, tariff, and customer details

### 🧠 AI/ML Engine
- **Bill Prediction**: ML model trained on consumption patterns
- **Solar Sizing**: Optimal capacity based on location-specific yields
- **Multi-model Comparison**: Random Forest, Gradient Boosting, Ridge, Lasso

### 💹 Financial Analysis
- **ROI Calculation**: Return on Investment percentage
- **Payback Period**: Simple payback in years
- **NPV Analysis**: 25-year Net Present Value
- **LCOE**: Levelized Cost of Energy
- **IRR**: Internal Rate of Return

### 🌱 Environmental Impact
- **CO₂ Reduction**: Annual and lifetime emissions avoided
- **Trees Equivalent**: Visual impact representation
- **Grid Emission Factor**: India-specific calculations

### 📄 Report Generation
- **Professional PDF**: Beautiful, shareable reports
- **Customizable**: Include/exclude assumptions and disclaimers
- **Shareable Links**: Easy sharing with stakeholders

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Health check |
| `/api/v1/upload` | POST | Upload electricity bill |
| `/api/v1/extract/{file_id}` | POST | Extract bill data via OCR |
| `/api/v1/estimate/from-bill/{file_id}` | POST | Estimate from uploaded bill |
| `/api/v1/estimate/manual` | POST | Estimate from manual input |
| `/api/v1/estimate/quick` | POST | Quick estimation |
| `/api/v1/report/generate` | POST | Generate PDF report |
| `/api/v1/complete-flow` | POST | Complete flow in one call |

Full API documentation available at `http://localhost:8000/docs`

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
DEBUG=true
MODEL_PATH=models/pipeline_bill_predictor.pkl
DEFAULT_GRID_TARIFF=8.0
SECRET_KEY=your-secret-key
```

### Solar Yields by State

The system uses state-specific solar yields (kWh/kWp/year):

| State | Yield | State | Yield |
|-------|-------|-------|-------|
| Rajasthan | 1700 | Karnataka | 1580 |
| Gujarat | 1650 | Maharashtra | 1550 |
| Tamil Nadu | 1600 | Delhi | 1480 |

## 🧪 ML Model Training

### Train with Synthetic Data

```bash
cd model_training
python train_model.py --synthetic --samples 5000 --output ../backend/models
```

### Train with Custom Data

```bash
python train_model.py --data your_data.csv --output ../backend/models
```

### Evaluate Model

```bash
python evaluate_model.py \
    --model ../backend/models/pipeline_bill_predictor.pkl \
    --data data/electricity_bill_dataset.csv
```

**Target Accuracy**: MAE ≤ 15%

## 🐳 Docker Deployment

### Development

```bash
docker-compose up -d
```

### Production

```bash
docker-compose --profile production up -d
```

## 📈 Performance

- **End-to-end Latency**: < 60 seconds
- **OCR Accuracy**: 85%+ for supported utility formats
- **ML Model MAE**: < 15%

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [React](https://react.dev/) - Frontend library
- [Tailwind CSS](https://tailwindcss.com/) - Utility-first CSS
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) - OCR engine
- [WeasyPrint](https://weasyprint.org/) - PDF generation

---

<div align="center">

**Built with ❤️ for a sustainable future**

[Report Bug](https://github.com/your-repo/issues) · [Request Feature](https://github.com/your-repo/issues)

</div>
<!-- python start_server.py
python dump_db.py -->
