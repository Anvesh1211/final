"""
ML Model Training Pipeline for ImReady Solar Estimation Tool
Trains a model to predict electricity bills based on consumption patterns
"""
import os
import json
import argparse
import logging
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import (
    RandomForestRegressor, 
    GradientBoostingRegressor,
    AdaBoostRegressor
)
from sklearn.linear_model import Ridge, Lasso
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class ElectricityBillModelTrainer:
    """
    Model trainer for electricity bill prediction
    Based on appliance usage, location, and tariff data
    """
    
    # Feature definitions
    NUMERIC_FEATURES = [
        "Fan", "Refrigerator", "AirConditioner", "Television",
        "Monitor", "MotorPump", "MonthlyHours", "TariffRate"
    ]
    
    CATEGORICAL_FEATURES = ["Month", "City", "Company"]
    
    TARGET = "ElectricityBill"
    
    def __init__(self, data_path: str = None):
        """
        Initialize trainer
        
        Args:
            data_path: Path to training dataset CSV
        """
        self.data_path = data_path
        self.df = None
        self.pipeline = None
        self.best_model_name = None
        self.metrics = {}
        
    def load_data(self, data_path: str = None) -> pd.DataFrame:
        """
        Load and validate training data
        
        Args:
            data_path: Path to CSV file
            
        Returns:
            Loaded DataFrame
        """
        path = data_path or self.data_path
        if not path:
            raise ValueError("Data path not provided")
        
        logger.info(f"Loading data from {path}")
        
        df = pd.read_csv(path)
        logger.info(f"Loaded {len(df)} records")
        
        # Validate required columns
        required_cols = self.NUMERIC_FEATURES + self.CATEGORICAL_FEATURES + [self.TARGET]
        missing = set(required_cols) - set(df.columns)
        if missing:
            raise ValueError(f"Missing columns: {missing}")
        
        # Basic data cleaning
        df = df.dropna(subset=[self.TARGET])
        df[self.NUMERIC_FEATURES] = df[self.NUMERIC_FEATURES].fillna(0)
        
        self.df = df
        return df
    
    def generate_synthetic_data(self, n_samples: int = 5000) -> pd.DataFrame:
        """
        Generate synthetic training data if no real data available
        
        Args:
            n_samples: Number of samples to generate
            
        Returns:
            Generated DataFrame
        """
        logger.info(f"Generating {n_samples} synthetic samples")
        
        np.random.seed(42)
        
        cities = [
            "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
            "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
            "Vadodara", "Shimla", "Chandigarh"
        ]
        
        companies = [
            "MSEDCL", "Tata Power Company Ltd.", "NHPC",
            "Power Grid Corp", "BSES", "BESCOM", "Jyoti Structure",
            "Ratnagiri Gas and Power Pvt. Ltd. (RGPPL)"
        ]
        
        data = {
            "Fan": np.random.randint(1, 25, n_samples),
            "Refrigerator": np.random.randint(1, 30, n_samples),
            "AirConditioner": np.random.randint(0, 10, n_samples),
            "Television": np.random.randint(1, 25, n_samples),
            "Monitor": np.random.randint(0, 20, n_samples),
            "MotorPump": np.random.randint(0, 5, n_samples),
            "Month": np.random.randint(1, 13, n_samples),
            "City": np.random.choice(cities, n_samples),
            "Company": np.random.choice(companies, n_samples),
            "MonthlyHours": np.random.randint(100, 600, n_samples),
            "TariffRate": np.round(np.random.uniform(5.0, 12.0, n_samples), 2)
        }
        
        df = pd.DataFrame(data)
        
        # Calculate realistic electricity bill based on appliances
        # Base consumption per appliance (kWh/month average)
        appliance_kwh = {
            "Fan": 30,           # 75W * 400h
            "Refrigerator": 45,  # 150W * 300h
            "AirConditioner": 180,  # 1.5kW * 120h
            "Television": 20,    # 100W * 200h
            "Monitor": 25,       # 80W * 300h
            "MotorPump": 100     # 1kW * 100h
        }
        
        # Calculate total kWh
        total_kwh = (
            df["Fan"] * appliance_kwh["Fan"] / 10 +
            df["Refrigerator"] * appliance_kwh["Refrigerator"] / 10 +
            df["AirConditioner"] * appliance_kwh["AirConditioner"] +
            df["Television"] * appliance_kwh["Television"] / 10 +
            df["Monitor"] * appliance_kwh["Monitor"] / 10 +
            df["MotorPump"] * appliance_kwh["MotorPump"]
        )
        
        # Add seasonal factor
        season_factor = df["Month"].apply(
            lambda m: 1.3 if m in [4, 5, 6] else (0.9 if m in [11, 12, 1, 2] else 1.0)
        )
        
        # Add hours factor
        hours_factor = df["MonthlyHours"] / 300
        
        # Calculate bill
        df["ElectricityBill"] = np.round(
            total_kwh * season_factor * hours_factor * df["TariffRate"] +
            np.random.normal(0, 50, n_samples),  # Add some noise
            2
        )
        
        # Ensure positive values
        df["ElectricityBill"] = df["ElectricityBill"].clip(lower=100)
        
        self.df = df
        return df
    
    def create_preprocessing_pipeline(self):
        """
        Create sklearn preprocessing pipeline
        """
        preprocessor = ColumnTransformer([
            ("num", StandardScaler(), self.NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), self.CATEGORICAL_FEATURES)
        ])
        
        return preprocessor
    
    def train_and_compare_models(self, test_size: float = 0.2) -> dict:
        """
        Train multiple models and compare performance
        
        Args:
            test_size: Fraction of data to use for testing
            
        Returns:
            Dictionary with model comparison results
        """
        if self.df is None:
            raise ValueError("Data not loaded. Call load_data() or generate_synthetic_data() first.")
        
        logger.info("Starting model training...")
        
        # Prepare features and target
        X = self.df[self.NUMERIC_FEATURES + self.CATEGORICAL_FEATURES]
        y = self.df[self.TARGET]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        logger.info(f"Training set: {len(X_train)}, Test set: {len(X_test)}")
        
        # Define models to compare
        models = {
            "RandomForest": RandomForestRegressor(
                n_estimators=300,
                max_depth=15,
                min_samples_split=5,
                random_state=42,
                n_jobs=-1
            ),
            "GradientBoosting": GradientBoostingRegressor(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                random_state=42
            ),
            "AdaBoost": AdaBoostRegressor(
                n_estimators=100,
                random_state=42
            ),
            "Ridge": Ridge(alpha=1.0),
            "Lasso": Lasso(alpha=0.1)
        }
        
        preprocessor = self.create_preprocessing_pipeline()
        results = []
        best_score = float("inf")
        best_model = None
        
        for name, model in models.items():
            logger.info(f"Training {name}...")
            
            # Create pipeline
            pipeline = Pipeline([
                ("preprocessor", preprocessor),
                ("model", model)
            ])
            
            # Train
            pipeline.fit(X_train, y_train)
            
            # Predict
            y_pred = pipeline.predict(X_test)
            
            # Calculate metrics
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            r2 = r2_score(y_test, y_pred)
            mape = np.mean(np.abs((y_test - y_pred) / y_test)) * 100
            
            results.append({
                "Model": name,
                "MAE": round(mae, 2),
                "RMSE": round(rmse, 2),
                "R²": round(r2, 4),
                "MAPE": round(mape, 2)
            })
            
            logger.info(f"{name}: MAE={mae:.2f}, R²={r2:.4f}")
            
            # Track best model
            if mae < best_score:
                best_score = mae
                best_model = pipeline
                self.best_model_name = name
        
        self.pipeline = best_model
        self.metrics = {
            "comparison": results,
            "best_model": self.best_model_name,
            "test_mae": best_score,
            "training_date": datetime.now().isoformat(),
            "train_samples": len(X_train),
            "test_samples": len(X_test)
        }
        
        return results
    
    def cross_validate(self, cv: int = 5):
        """
        Perform cross-validation on best model
        
        Args:
            cv: Number of folds
        """
        if self.pipeline is None:
            raise ValueError("Model not trained. Call train_and_compare_models() first.")
        
        X = self.df[self.NUMERIC_FEATURES + self.CATEGORICAL_FEATURES]
        y = self.df[self.TARGET]
        
        logger.info(f"Performing {cv}-fold cross-validation...")
        
        scores = cross_val_score(
            self.pipeline, X, y,
            cv=cv,
            scoring="neg_mean_absolute_error",
            n_jobs=-1
        )
        
        cv_mae = -scores.mean()
        cv_std = scores.std()
        
        logger.info(f"CV MAE: {cv_mae:.2f} (+/- {cv_std:.2f})")
        
        self.metrics["cv_mae"] = round(cv_mae, 2)
        self.metrics["cv_std"] = round(cv_std, 2)
        
        return cv_mae, cv_std
    
    def save_model(self, output_dir: str = "models"):
        """
        Save trained model and metadata
        
        Args:
            output_dir: Directory to save model files
        """
        if self.pipeline is None:
            raise ValueError("Model not trained")
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save pipeline
        model_path = output_path / "pipeline_bill_predictor.pkl"
        joblib.dump(self.pipeline, model_path)
        logger.info(f"Model saved to {model_path}")
        
        # Save metrics
        metrics_path = output_path / "model_metrics.json"
        with open(metrics_path, "w") as f:
            json.dump(self.metrics, f, indent=2)
        logger.info(f"Metrics saved to {metrics_path}")
        
        # Save feature columns
        features_path = output_path / "feature_columns.json"
        with open(features_path, "w") as f:
            json.dump({
                "numeric": self.NUMERIC_FEATURES,
                "categorical": self.CATEGORICAL_FEATURES,
                "target": self.TARGET
            }, f, indent=2)
        
        # Save comparison results
        if "comparison" in self.metrics:
            comparison_df = pd.DataFrame(self.metrics["comparison"])
            comparison_path = output_path / "model_performance_comparison.csv"
            comparison_df.to_csv(comparison_path, index=False)
            logger.info(f"Comparison saved to {comparison_path}")
        
        return model_path
    
    def save_training_data(self, output_path: str):
        """
        Save training data to CSV
        
        Args:
            output_path: Path to save CSV
        """
        if self.df is None:
            raise ValueError("No data to save")
        
        self.df.to_csv(output_path, index=False)
        logger.info(f"Training data saved to {output_path}")


def main():
    """Main training script"""
    parser = argparse.ArgumentParser(
        description="Train electricity bill prediction model"
    )
    parser.add_argument(
        "--data",
        type=str,
        default=None,
        help="Path to training data CSV"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="../backend/models",
        help="Output directory for model files"
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Generate synthetic data if no real data available"
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=5000,
        help="Number of synthetic samples to generate"
    )
    
    args = parser.parse_args()
    
    trainer = ElectricityBillModelTrainer()
    
    # Load or generate data
    if args.data and Path(args.data).exists():
        trainer.load_data(args.data)
    elif args.synthetic or not args.data:
        logger.info("Generating synthetic training data...")
        trainer.generate_synthetic_data(args.samples)
        
        # Save generated data
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        trainer.save_training_data(data_dir / "electricity_bill_dataset.csv")
    else:
        raise FileNotFoundError(f"Data file not found: {args.data}")
    
    # Train and compare models
    results = trainer.train_and_compare_models()
    
    print("\n" + "=" * 60)
    print("MODEL COMPARISON RESULTS")
    print("=" * 60)
    print(pd.DataFrame(results).to_string(index=False))
    print("=" * 60)
    print(f"Best Model: {trainer.best_model_name}")
    print("=" * 60)
    
    # Cross-validation
    trainer.cross_validate()
    
    # Save model
    model_path = trainer.save_model(args.output)
    
    print(f"\n✅ Model saved to: {model_path}")
    print(f"📊 MAE Target: ≤15% - Achieved MAE: {trainer.metrics.get('cv_mae', 'N/A')}")


if __name__ == "__main__":
    main()

