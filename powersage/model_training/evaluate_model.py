"""
Model Evaluation Script for ImReady Solar Estimation
Evaluates trained model performance on test data
"""
import os
import json
import argparse
import logging
from pathlib import Path

import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_model(model_path: str):
    """Load trained model pipeline"""
    logger.info(f"Loading model from {model_path}")
    return joblib.load(model_path)


def evaluate_model(model, test_data: pd.DataFrame, target_col: str = "ElectricityBill"):
    """
    Evaluate model on test data
    
    Args:
        model: Trained model pipeline
        test_data: Test DataFrame
        target_col: Name of target column
        
    Returns:
        Dictionary with evaluation metrics
    """
    feature_cols = [
        "Fan", "Refrigerator", "AirConditioner", "Television",
        "Monitor", "MotorPump", "Month", "City", "Company",
        "MonthlyHours", "TariffRate"
    ]
    
    X_test = test_data[feature_cols]
    y_test = test_data[target_col]
    
    # Predictions
    y_pred = model.predict(X_test)
    
    # Metrics
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    mape = np.mean(np.abs((y_test - y_pred) / y_test)) * 100
    
    # Per-sample analysis
    errors = np.abs(y_test - y_pred)
    percentage_errors = np.abs((y_test - y_pred) / y_test) * 100
    
    metrics = {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "r2": round(r2, 4),
        "mape": round(mape, 2),
        "max_error": round(errors.max(), 2),
        "min_error": round(errors.min(), 2),
        "median_error": round(np.median(errors), 2),
        "error_std": round(errors.std(), 2),
        "within_5pct": round((percentage_errors <= 5).mean() * 100, 1),
        "within_10pct": round((percentage_errors <= 10).mean() * 100, 1),
        "within_15pct": round((percentage_errors <= 15).mean() * 100, 1),
        "samples_evaluated": len(y_test)
    }
    
    return metrics, y_test, y_pred


def plot_evaluation(y_test, y_pred, output_dir: str = "evaluation_plots"):
    """
    Generate evaluation plots
    
    Args:
        y_test: Actual values
        y_pred: Predicted values
        output_dir: Directory to save plots
    """
    Path(output_dir).mkdir(exist_ok=True)
    
    # Actual vs Predicted
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    
    # Plot 1: Actual vs Predicted scatter
    ax1 = axes[0, 0]
    ax1.scatter(y_test, y_pred, alpha=0.5, edgecolors='none')
    ax1.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    ax1.set_xlabel('Actual Bill (₹)')
    ax1.set_ylabel('Predicted Bill (₹)')
    ax1.set_title('Actual vs Predicted')
    
    # Plot 2: Error distribution
    ax2 = axes[0, 1]
    errors = y_test - y_pred
    ax2.hist(errors, bins=50, edgecolor='black', alpha=0.7)
    ax2.axvline(x=0, color='r', linestyle='--')
    ax2.set_xlabel('Prediction Error (₹)')
    ax2.set_ylabel('Frequency')
    ax2.set_title('Error Distribution')
    
    # Plot 3: Percentage error distribution
    ax3 = axes[1, 0]
    pct_errors = (y_test - y_pred) / y_test * 100
    ax3.hist(pct_errors, bins=50, edgecolor='black', alpha=0.7)
    ax3.axvline(x=0, color='r', linestyle='--')
    ax3.axvline(x=-15, color='orange', linestyle='--', label='±15%')
    ax3.axvline(x=15, color='orange', linestyle='--')
    ax3.set_xlabel('Percentage Error (%)')
    ax3.set_ylabel('Frequency')
    ax3.set_title('Percentage Error Distribution')
    ax3.legend()
    
    # Plot 4: Residuals vs Predicted
    ax4 = axes[1, 1]
    ax4.scatter(y_pred, errors, alpha=0.5, edgecolors='none')
    ax4.axhline(y=0, color='r', linestyle='--')
    ax4.set_xlabel('Predicted Bill (₹)')
    ax4.set_ylabel('Residual (₹)')
    ax4.set_title('Residuals vs Predicted')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/model_evaluation.png", dpi=150, bbox_inches='tight')
    plt.close()
    
    logger.info(f"Plots saved to {output_dir}/model_evaluation.png")


def generate_evaluation_report(metrics: dict, output_path: str):
    """
    Generate detailed evaluation report
    
    Args:
        metrics: Evaluation metrics dictionary
        output_path: Path to save report
    """
    report = []
    report.append("=" * 60)
    report.append("MODEL EVALUATION REPORT")
    report.append("=" * 60)
    report.append("")
    report.append("ACCURACY METRICS")
    report.append("-" * 40)
    report.append(f"Mean Absolute Error (MAE): ₹{metrics['mae']}")
    report.append(f"Root Mean Square Error (RMSE): ₹{metrics['rmse']}")
    report.append(f"R² Score: {metrics['r2']}")
    report.append(f"Mean Absolute Percentage Error (MAPE): {metrics['mape']}%")
    report.append("")
    report.append("ERROR ANALYSIS")
    report.append("-" * 40)
    report.append(f"Max Error: ₹{metrics['max_error']}")
    report.append(f"Min Error: ₹{metrics['min_error']}")
    report.append(f"Median Error: ₹{metrics['median_error']}")
    report.append(f"Error Std Dev: ₹{metrics['error_std']}")
    report.append("")
    report.append("PREDICTION ACCURACY")
    report.append("-" * 40)
    report.append(f"Within 5% error: {metrics['within_5pct']}%")
    report.append(f"Within 10% error: {metrics['within_10pct']}%")
    report.append(f"Within 15% error: {metrics['within_15pct']}%")
    report.append("")
    report.append(f"Samples Evaluated: {metrics['samples_evaluated']}")
    report.append("")
    
    # Target check
    target_met = metrics['mape'] <= 15
    report.append("=" * 60)
    report.append(f"TARGET CHECK: MAE ≤ 15%")
    report.append(f"Result: {'✅ PASSED' if target_met else '❌ NOT MET'}")
    report.append(f"Actual MAPE: {metrics['mape']}%")
    report.append("=" * 60)
    
    report_text = "\n".join(report)
    
    with open(output_path, "w") as f:
        f.write(report_text)
    
    print(report_text)
    logger.info(f"Report saved to {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Evaluate trained model")
    parser.add_argument(
        "--model",
        type=str,
        default="../backend/models/pipeline_bill_predictor.pkl",
        help="Path to trained model"
    )
    parser.add_argument(
        "--data",
        type=str,
        default="data/electricity_bill_dataset.csv",
        help="Path to test data"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="evaluation_results",
        help="Output directory"
    )
    
    args = parser.parse_args()
    
    # Load model
    model = load_model(args.model)
    
    # Load test data
    test_data = pd.read_csv(args.data)
    
    # Use 20% for evaluation
    test_data = test_data.sample(frac=0.2, random_state=42)
    
    # Evaluate
    metrics, y_test, y_pred = evaluate_model(model, test_data)
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    # Save metrics
    with open(output_dir / "metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    
    # Generate plots
    plot_evaluation(y_test.values, y_pred, str(output_dir))
    
    # Generate report
    generate_evaluation_report(metrics, str(output_dir / "evaluation_report.txt"))


if __name__ == "__main__":
    main()

