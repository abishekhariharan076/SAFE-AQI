"""
LSTM Neural Network for AQI Prediction

Deep learning model for time-series forecasting.
"""
import numpy as np
import pandas as pd
from typing import Tuple, Optional
import joblib
from pathlib import Path

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from tensorflow.keras.optimizers import Adam

from config import ModelConfig


class LSTMModel:
    """
    LSTM model for AQI time-series prediction.
    """

    def __init__(
        self,
        sequence_length: int = 168,
        n_features: int = 10,
        units: list = None,
        dropout: float = 0.2,
    ):
        """
        Initialize LSTM model.

        Args:
            sequence_length: Length of input sequences
            n_features: Number of input features
            units: List of LSTM layer units
            dropout: Dropout rate
        """
        self.sequence_length = sequence_length
        self.n_features = n_features
        self.units = units or ModelConfig.LSTM.UNITS
        self.dropout = dropout
        self.model = None
        self.history = None

    def create_model(self) -> Sequential:
        """
        Build LSTM model architecture.

        Returns:
            Compiled Keras model
        """
        model = Sequential()

        # First LSTM layer with Input
        model.add(Input(shape=(self.sequence_length, self.n_features)))
        model.add(LSTM(self.units[0], return_sequences=True))
        model.add(Dropout(self.dropout))

        # Second LSTM layer
        model.add(LSTM(self.units[1]))
        model.add(Dropout(self.dropout))

        # Dense output layer
        model.add(Dense(1))

        # Compile model
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss="mse",
            metrics=["mae"],
        )

        self.model = model
        return model

    def prepare_sequences(
        self,
        data: np.ndarray,
        targets: np.ndarray = None,
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Create sequences for LSTM training.

        Args:
            data: Input features array
            targets: Target values (optional)

        Returns:
            Tuple of (sequences, targets) or just sequences
        """
        sequences = []
        sequence_targets = []

        for i in range(len(data) - self.sequence_length):
            seq = data[i : i + self.sequence_length]
            sequences.append(seq)

            if targets is not None:
                sequence_targets.append(targets[i + self.sequence_length - 1])

        sequences = np.array(sequences)

        if targets is not None:
            sequence_targets = np.array(sequence_targets)
            return sequences, sequence_targets

        return sequences, None

    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        epochs: int = None,
        batch_size: int = None,
        model_path: str = None,
    ) -> dict:
        """
        Train the LSTM model.

        Args:
            X_train: Training sequences
            y_train: Training targets
            X_val: Validation sequences
            y_val: Validation targets
            epochs: Number of training epochs
            batch_size: Batch size
            model_path: Path to save best model

        Returns:
            Training history
        """
        if self.model is None:
            self.create_model()

        epochs = epochs or ModelConfig.LSTM.EPOCHS
        batch_size = batch_size or ModelConfig.LSTM.BATCH_SIZE

        # Prepare sequences
        X_train_seq, y_train_seq = self.prepare_sequences(X_train, y_train)
        X_val_seq, y_val_seq = self.prepare_sequences(X_val, y_val)

        print(f"Training sequences shape: {X_train_seq.shape}")
        print(f"Validation sequences shape: {X_val_seq.shape}")

        # Callbacks
        callbacks = []

        if model_path:
            checkpoint = ModelCheckpoint(
                model_path,
                monitor="val_loss",
                save_best_only=True,
                save_weights_only=False,
                verbose=1,
            )
            callbacks.append(checkpoint)

        early_stop = EarlyStopping(
            monitor="val_loss",
            patience=ModelConfig.LSTM.EARLY_STOPPING_PATIENCE,
            restore_best_weights=True,
            verbose=1,
        )
        callbacks.append(early_stop)

        # Train model
        history = self.model.fit(
            X_train_seq,
            y_train_seq,
            validation_data=(X_val_seq, y_val_seq),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1,
        )

        self.history = history
        return history.history

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions.

        Args:
            X: Input sequences

        Returns:
            Predicted values
        """
        if self.model is None:
            raise ValueError("Model not created or loaded")

        # Ensure input is in correct shape
        if len(X.shape) == 2:
            X = X.reshape(-1, self.sequence_length, self.n_features)

        predictions = self.model.predict(X)
        return predictions.flatten()

    def evaluate(
        self,
        X_test: np.ndarray,
        y_test: np.ndarray,
    ) -> dict:
        """
        Evaluate model on test data.

        Args:
            X_test: Test sequences
            y_test: Test targets

        Returns:
            Dictionary of evaluation metrics
        """
        X_test_seq, y_test_seq = self.prepare_sequences(X_test, y_test)

        predictions = self.predict(X_test_seq)

        # Calculate metrics
        mae = np.mean(np.abs(predictions - y_test_seq))
        rmse = np.sqrt(np.mean((predictions - y_test_seq) ** 2))

        # R² score
        ss_res = np.sum((y_test_seq - predictions) ** 2)
        ss_tot = np.sum((y_test_seq - np.mean(y_test_seq)) ** 2)
        r2 = 1 - (ss_res / ss_tot)

        # MAPE (Mean Absolute Percentage Error)
        mape = np.mean(np.abs((y_test_seq - predictions) / y_test_seq)) * 100

        return {
            "mae": mae,
            "rmse": rmse,
            "r2": r2,
            "mape": mape,
        }

    def save(self, path: str):
        """Save model to disk."""
        if self.model is None:
            raise ValueError("No model to save")

        self.model.save(path)
        print(f"Model saved to {path}")

    def load(self, path: str):
        """Load model from disk."""
        self.model = load_model(path)
        print(f"Model loaded from {path}")
