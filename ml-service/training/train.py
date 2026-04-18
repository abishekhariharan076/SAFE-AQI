"""
Model Training Pipeline

End-to-end training for AQI prediction models.
"""
import os
import sys
import json
import numpy as np
import pandas as pd
from datetime import datetime
from pathlib import Path
from sklearn.model_selection import train_test_split

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import ModelConfig, TrainingConfig, MODELS_DIR
from preprocessing.data_loader import AQIDataLoader
from preprocessing.feature_engineering import AQIFeatureEngineer
from models.lstm_model import LSTMModel
from models.random_forest import RandomForestModel
from models.linear_regression import LinearRegressionModel


def load_and_prepare_data(location_id: str, hours: int = 2160):
    """
    Load data and create features.

    Args:
        location_id: Location identifier
        hours: Hours of historical data

    Returns:
        Tuple of (features_df, feature_columns)
    """
    print(f"\n{'='*50}")
    print(f"Loading data for location: {location_id}")
    print(f"{'='*50}")

    # Load data
    loader = AQIDataLoader()
    df = loader.load_historical_aqi(location_id, hours=hours)

    if df.empty:
        print("No data available. Exiting.")
        return None, None

    # Check data quality
    quality = loader.check_data_quality(df)
    print(f"\nData Quality Report:")
    print(f"  Total records: {quality['total_records']}")
    print(f"  Date range: {quality['date_range']['start']} to {quality['date_range']['end']}")
    print(f"  Completeness: {quality['data_completeness']*100:.1f}%")

    if quality['total_records'] < TrainingConfig.MIN_DATA_POINTS:
        print(f"\nInsufficient data. Need at least {TrainingConfig.MIN_DATA_POINTS} records.")
        return None, None

    # Create features
    print("\nCreating features...")
    engineer = AQIFeatureEngineer()
    features_df = engineer.create_features(
        df,
        lag_hours=[1, 6, 12, 24],
        rolling_windows=[6, 12, 24],
    )

    print(f"Features created. Shape: {features_df.shape}")
    print(f"Features: {list(features_df.columns)}")

    return features_df, engineer


def split_data(df: pd.DataFrame, target_col: str = "target"):
    """
    Split data into train/val/test sets.

    Args:
        df: Features DataFrame
        target_col: Target column name

    Returns:
        Tuple of (X_train, X_val, X_test, y_train, y_val, y_test)
    """
    # Separate features and target
    feature_cols = [col for col in df.columns if col != target_col]
    X = df[feature_cols].values
    y = df[target_col].values

    # First split: train+val vs test
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y,
        test_size=TrainingConfig.TEST_RATIO,
        random_state=TrainingConfig.RANDOM_SEED,
        shuffle=False,  # Keep time order
    )

    # Second split: train vs val
    val_ratio = TrainingConfig.VAL_RATIO / (TrainingConfig.TRAIN_RATIO + TrainingConfig.VAL_RATIO)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val,
        test_size=val_ratio,
        random_state=TrainingConfig.RANDOM_SEED,
        shuffle=False,
    )

    print(f"\nData Split:")
    print(f"  Train: {len(X_train)} samples")
    print(f"  Val: {len(X_val)} samples")
    print(f"  Test: {len(X_test)} samples")

    return X_train, X_val, X_test, y_train, y_val, y_test, feature_cols


def train_lstm(X_train, X_val, X_test, y_train, y_val, y_test, feature_cols):
    """Train LSTM model."""
    print(f"\n{'='*50}")
    print("Training LSTM Model")
    print(f"{'='*50}")

    # Normalize features
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    X_test_scaled = scaler.transform(X_test)

    # Save scaler
    scaler_path = MODELS_DIR / "lstm_scaler.pkl"
    joblib.dump(scaler, scaler_path)
    print(f"Scaler saved to {scaler_path}")

    model = LSTMModel(
        sequence_length=ModelConfig.LSTM.SEQUENCE_LENGTH,
        n_features=len(feature_cols),
    )

    model.create_model()

    history = model.train(
        X_train_scaled, y_train,
        X_val_scaled, y_val,
        epochs=ModelConfig.LSTM.EPOCHS,
        batch_size=ModelConfig.LSTM.BATCH_SIZE,
        model_path=str(MODELS_DIR / "lstm_best.h5"),
    )

    # Evaluate
    metrics = model.evaluate(X_test_scaled, y_test)
    print(f"\nLSTM Test Metrics:")
    print(f"  MAE: {metrics['mae']:.2f}")
    print(f"  RMSE: {metrics['rmse']:.2f}")
    print(f"  R²: {metrics['r2']:.4f}")
    print(f"  MAPE: {metrics['mape']:.2f}%")

    # Save model config
    config = {
        "model_type": "lstm",
        "feature_cols": feature_cols,
        "scaler_path": str(scaler_path),
        "metrics": metrics,
        "trained_at": datetime.now().isoformat(),
    }
    with open(MODELS_DIR / "lstm_config.json", "w") as f:
        json.dump(config, f, indent=2)

    return model, metrics


def train_random_forest(X_train, X_val, X_test, y_train, y_val, y_test, feature_cols):
    """Train Random Forest model."""
    print(f"\n{'='*50}")
    print("Training Random Forest Model")
    print(f"{'='*50}")

    model = RandomForestModel()
    model.create_model()
    model.train(X_train, y_train)

    # Evaluate
    metrics = model.evaluate(X_test, y_test)
    print(f"\nRandom Forest Test Metrics:")
    print(f"  MAE: {metrics['mae']:.2f}")
    print(f"  RMSE: {metrics['rmse']:.2f}")
    print(f"  R²: {metrics['r2']:.4f}")
    print(f"  MAPE: {metrics['mape']:.2f}%")

    # Feature importance
    importance_df = model.get_feature_importance(feature_cols)
    print(f"\nTop 5 Features:")
    print(importance_df.head())

    # Save model
    model_path = MODELS_DIR / "random_forest.pkl"
    model.save(model_path)

    # Save config
    config = {
        "model_type": "random_forest",
        "feature_cols": feature_cols,
        "metrics": metrics,
        "feature_importance": importance_df.to_dict("records"),
        "trained_at": datetime.now().isoformat(),
    }
    with open(MODELS_DIR / "random_forest_config.json", "w") as f:
        json.dump(config, f, indent=2)

    return model, metrics


def train_linear_regression(X_train, X_val, X_test, y_train, y_val, y_test, feature_cols):
    """Train Linear Regression baseline."""
    print(f"\n{'='*50}")
    print("Training Linear Regression Baseline")
    print(f"{'='*50}")

    model = LinearRegressionModel(model_type="linear")
    model.create_model()
    model.train(X_train, y_train)

    # Evaluate
    metrics = model.evaluate(X_test, y_test)
    print(f"\nLinear Regression Test Metrics:")
    print(f"  MAE: {metrics['mae']:.2f}")
    print(f"  RMSE: {metrics['rmse']:.2f}")
    print(f"  R²: {metrics['r2']:.4f}")
    print(f"  MAPE: {metrics['mape']:.2f}%")

    # Save model
    model_path = MODELS_DIR / "linear_regression.pkl"
    model.save(model_path)

    # Save config
    config = {
        "model_type": "linear_regression",
        "feature_cols": feature_cols,
        "metrics": metrics,
        "trained_at": datetime.now().isoformat(),
    }
    with open(MODELS_DIR / "linear_regression_config.json", "w") as f:
        json.dump(config, f, indent=2)

    return model, metrics


def main():
    """Main training pipeline."""
    print("="*60)
    print("AQI Prediction Model Training Pipeline")
    print("="*60)

    # Configuration
    location_id = os.getenv("TRAIN_LOCATION_ID", "loc_001")
    hours = int(os.getenv("TRAIN_HOURS", "2160"))  # 90 days

    # Load and prepare data
    features_df, engineer = load_and_prepare_data(location_id, hours)

    if features_df is None:
        print("\nTraining aborted due to insufficient data.")
        return

    # Split data
    X_train, X_val, X_test, y_train, y_val, y_test, feature_cols = split_data(
        features_df,
        target_col="target",
    )

    # Train models
    results = {}

    # Train Random Forest (recommended for tabular data)
    try:
        rf_model, rf_metrics = train_random_forest(
            X_train, X_val, X_test, y_train, y_val, y_test, feature_cols
        )
        results["random_forest"] = rf_metrics
    except Exception as e:
        print(f"Random Forest training failed: {e}")

    # Train Linear Regression baseline
    try:
        lr_model, lr_metrics = train_linear_regression(
            X_train, X_val, X_test, y_train, y_val, y_test, feature_cols
        )
        results["linear_regression"] = lr_metrics
    except Exception as e:
        print(f"Linear Regression training failed: {e}")

    # Train LSTM (requires more data)
    if len(X_train) > 1000:
        try:
            lstm_model, lstm_metrics = train_lstm(
                X_train, X_val, X_test, y_train, y_val, y_test, feature_cols
            )
            results["lstm"] = lstm_metrics
        except Exception as e:
            print(f"LSTM training failed: {e}")
    else:
        print("\nSkipping LSTM - insufficient data (need > 1000 samples)")

    # Summary
    print("\n" + "="*60)
    print("Training Summary")
    print("="*60)

    for model_name, metrics in results.items():
        print(f"\n{model_name.upper()}:")
        print(f"  MAE: {metrics['mae']:.2f}")
        print(f"  RMSE: {metrics['rmse']:.2f}")
        print(f"  R²: {metrics['r2']:.4f}")

    # Determine best model
    if results:
        best_model = min(results.keys(), key=lambda k: results[k]["mae"])
        print(f"\nBest Model (lowest MAE): {best_model.upper()}")

    print("\nTraining complete!")
    print(f"Models saved to: {MODELS_DIR}")


if __name__ == "__main__":
    import joblib  # Import here to avoid issues when module is imported
    main()
