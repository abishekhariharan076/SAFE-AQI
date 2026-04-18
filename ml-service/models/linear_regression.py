"""
Linear Regression Baseline Model

Simple linear model for AQI prediction baseline.
"""
import numpy as np
import pandas as pd
from typing import Optional
import joblib
from pathlib import Path

from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from config import ModelConfig


class LinearRegressionModel:
    """
    Linear Regression model as baseline for AQI prediction.
    """

    def __init__(
        self,
        model_type: str = "linear",
        alpha: float = 1.0,
        fit_intercept: bool = None,
        random_state: int = 42,
    ):
        """
        Initialize linear model.

        Args:
            model_type: 'linear', 'ridge', or 'lasso'
            alpha: Regularization strength (for Ridge/Lasso)
            fit_intercept: Whether to fit intercept
            random_state: Random seed
        """
        self.model_type = model_type
        self.alpha = alpha
        self.fit_intercept = fit_intercept or ModelConfig.LinearRegression.FIT_INTERCEPT
        self.random_state = random_state

        self.model = None
        self.coefficients = None
        self.intercept = None

    def create_model(self):
        """Create appropriate linear model."""
        if self.model_type == "ridge":
            self.model = Ridge(
                alpha=self.alpha,
                fit_intercept=self.fit_intercept,
                random_state=self.random_state,
            )
        elif self.model_type == "lasso":
            self.model = Lasso(
                alpha=self.alpha,
                fit_intercept=self.fit_intercept,
                random_state=self.random_state,
                max_iter=10000,
            )
        else:
            self.model = LinearRegression(
                fit_intercept=self.fit_intercept,
                n_jobs=ModelConfig.LinearRegression.N_JOBS,
            )

        return self.model

    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
    ):
        """
        Train the linear model.

        Args:
            X_train: Training features
            y_train: Training targets
        """
        if self.model is None:
            self.create_model()

        print(f"Training {self.model_type} regression with {len(X_train)} samples...")
        self.model.fit(X_train, y_train)

        # Store coefficients
        if hasattr(self.model, "coef_"):
            self.coefficients = self.model.coef_
        if hasattr(self.model, "intercept_"):
            self.intercept = self.model.intercept_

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

    def get_feature_coefficients(
        self,
        feature_names: list,
    ) -> pd.DataFrame:
        """
        Get feature coefficients ranking.

        Args:
            feature_names: List of feature names

        Returns:
            DataFrame with coefficients
        """
        if self.coefficients is None:
            raise ValueError("Model not trained yet")

        coef_df = pd.DataFrame({
            "feature": feature_names,
            "coefficient": self.coefficients,
        }).sort_values("coefficient", key=abs, ascending=False)

        return coef_df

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
