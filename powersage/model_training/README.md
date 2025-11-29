# Model Training Pipeline - ImReady Solar Estimation

This directory contains the ML training pipeline for the electricity bill prediction model.

## Overview

The model predicts electricity bills based on:
- Appliance counts (Fan, Refrigerator, AC, TV, Monitor, Motor Pump)
- Monthly usage hours
- Tariff rate
- Location (City)
- Utility company

The bill prediction is then used to derive solar installation recommendations.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Train Model

**With synthetic data (default):**
```bash
python train_model.py --synthetic --samples 5000 --output ../backend/models
```

**With your own data:**
```bash
python train_model.py --data your_data.csv --output ../backend/models
```

### 3. Evaluate Model

```bash
python evaluate_model.py --model ../backend/models/pipeline_bill_predictor.pkl --data data/electricity_bill_dataset.csv
```

## Data Format

Your training data CSV should have these columns:

| Column | Type | Description |
|--------|------|-------------|
| Fan | int | Number of fans |
| Refrigerator | int | Number of refrigerators |
| AirConditioner | int | Number of ACs |
| Television | int | Number of TVs |
| Monitor | int | Number of monitors |
| MotorPump | int | Number of motor pumps |
| Month | int | Month number (1-12) |
| City | str | City name |
| Company | str | Utility company name |
| MonthlyHours | int | Total usage hours per month |
| TariffRate | float | Electricity rate (₹/kWh) |
| ElectricityBill | float | Target: Monthly bill (₹) |

## Model Performance

The pipeline trains and compares multiple models:
- Random Forest
- Gradient Boosting
- AdaBoost
- Ridge Regression
- Lasso Regression

Target accuracy: **MAE ≤ 15%**

## Output Files

After training, the following files are generated in the output directory:

- `pipeline_bill_predictor.pkl` - Trained model pipeline
- `model_metrics.json` - Training metrics
- `feature_columns.json` - Feature definitions
- `model_performance_comparison.csv` - Model comparison results

## Retraining

To retrain with new data:

1. Prepare your data in the required format
2. Run the training script:
   ```bash
   python train_model.py --data new_data.csv --output ../backend/models
   ```
3. Verify with evaluation:
   ```bash
   python evaluate_model.py --model ../backend/models/pipeline_bill_predictor.pkl --data new_data.csv
   ```

## Integration

The trained model is automatically loaded by the backend API at startup from:
```
backend/models/pipeline_bill_predictor.pkl
```

Ensure this path is correct in the backend configuration (`app/core/config.py`).

