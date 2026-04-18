"""
Random Forest Regressor for AQI Prediction

Ensemble tree-based model for feature-based prediction.
"""
import numpy as np
import pandas as pd
from typing import Tuple, Optional
import joblib
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from config import ModelConfig


class RandomForestModel:
    """
    Random Forest model for AQI prediction.
    """

    def __init__(
        self,
        n_estimators: int = None,
        max_depth: int = None,
        min_samples_split: int = None,
        min_samples_leaf: int = None,
        random_state: int = 42,
    ):
        """
        Initialize Random Forest model.

        Args:
            n_estimators: Number of trees
            max_depth: Maximum tree depth
            min_samples_split: Minimum samples for split
            min_samples_leaf: Minimum samples per leaf
            random_state: Random seed
        """
        self.n_estimators = n_estimators or ModelConfig.RandomForest.N_ESTIMATORS
        self.max_depth = max_depth or ModelConfig.RandomForest.MAX_DEPTH
        self.min_samples_split = min_samples_split or ModelConfig.RandomForest.MIN_SAMPLES_SPLIT
        self.min_samples_leaf = min_samples_leaf or ModelConfig.RandomForest.MIN_SAMPLES_LEAF
        self.random_state = random_state

        self.model = None
        self.feature_importances = None

    def create_model(self) -> RandomForestRegressor:
        """
        Create Random Forest model.

        Returns:
            Configured Random Forest regressor
        """
        self.model = RandomForestRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            min_samples_split=self.min_samples_split,
            min_samples_leaf=self.min_samples_leaf,
            n_jobs=ModelConfig.RandomForest.N_JOBS,
            random_state=self.random_state,
            verbose=1,
        )
        return self.model

    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
    ):
        """
        Train the Random Forest model.

        Args:
            X_train: Training features
            y_train: Training targets
        """
        if self.model is None:
            self.create_model()

        print(f"Training Random Forest with {len(X_train)} samples...")
        self.model.fit(X_train, y_train)

        # Store feature importances
        self.feature_importances = self.model.feature_importances_

        print("Training complete!")

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions.

        Args:
            X: Input features

        Returns:
            Predicted values
        """
        if self.model is None:
            raise ValueError("Model not created or loaded")

        return self.model.predict(X)

    def evaluate(
        self,
        X_test: np.ndarray,
        y_test: np.ndarray,
    ) -> dict:
        """
        Evaluate model on test data.

        Args:
            X_test: Test features
            y_test: Test targets

        Returns:
            Dictionary of evaluation metrics
        """
        predictions = self.predict(X_test)

        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))
        r2 = r2_score(y_test, predictions)

        # MAPE
        mape = np.mean(np.abs((y_test - predictions) / y_test)) * 100

        return {
            "mae": mae,
            "rmse": rmse,
            "r2": r2,
            "mape": mape,
        }

    def get_feature_importance(
        self,
        feature_names: list,
    ) -> pd.DataFrame:
        """
        Get feature importance ranking.

        Args:
            feature_names: List of feature names

        Returns:
            DataFrame with feature importances
        """
        if self.feature_importances is None:
            raise ValueError("Model not trained yet")

        importance_df = pd.DataFrame({
            "feature": feature_names,
            "importance": self.feature_importances,
        }).sort_values("importance", ascending=False)

        return importance_df

    def save(self, path: str):
        """Save model to disk."""
        if self.model is None:
            raise ValueError("No model to save")

        joblib.dump(self.model, path)
        print(f"Model saved to {path}")

    def load(self, path: str):
        """Load model from disk."""
        self.model = joblib.load(path)
        print(f"Model loaded from {path}")
