"""
ML Service Configuration

Centralized configuration for model training and prediction.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base directories
BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / "saved_models"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
MODELS_DIR.mkdir(exist_ok=True)
NOTEBOOKS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

# Model Configuration
class ModelConfig:
    """Configuration for ML models."""

    # Prediction horizon (hours)
    PREDICTION_HORIZONS = [6, 12, 24]

    # Input sequence length (hours of historical data)
    SEQUENCE_LENGTH = 168  # 7 days

    # Features to use
    FEATURES = [
        "aqi_value",
        "pm25",
        "pm10",
        "hour",
        "day_of_week",
        "hour_sin",
        "hour_cos",
        "dow_sin",
        "dow_cos",
        "is_weekend",
        "aqi_lag_1",
        "aqi_lag_6",
        "aqi_lag_12",
        "aqi_lag_24",
        "pm25_lag_1",
        "pm25_lag_6",
        "pm25_lag_12",
        "pm10_lag_1",
        "pm10_lag_6",
        "pm10_lag_12",
        "aqi_rolling_mean_6",
        "aqi_rolling_std_6",
        "aqi_rolling_min_6",
        "aqi_rolling_max_6",
        "aqi_rolling_mean_12",
        "aqi_rolling_std_12",
        "aqi_rolling_min_12",
        "aqi_rolling_max_12",
        "aqi_rolling_mean_24",
        "aqi_rolling_std_24",
        "aqi_rolling_min_24",
        "aqi_rolling_max_24",
    ]

    # Model hyperparameters
    class LSTM:
        SEQUENCE_LENGTH = 168
        FEATURES = 10
        UNITS = [64, 32]
        DROPOUT = 0.2
        BATCH_SIZE = 32
        EPOCHS = 50
        EARLY_STOPPING_PATIENCE = 10
        VALIDATION_SPLIT = 0.2

    class RandomForest:
        N_ESTIMATORS = 100
        MAX_DEPTH = 20
        MIN_SAMPLES_SPLIT = 5
        MIN_SAMPLES_LEAF = 2
        N_JOBS = -1

    class LinearRegression:
        FIT_INTERCEPT = True
        COPY_X = True
        N_JOBS = -1

    # Evaluation metrics
    METRICS = ["mae", "rmse", "r2", "mape"]

# Training Configuration
class TrainingConfig:
    """Configuration for model training."""

    # Data split ratios
    TRAIN_RATIO = 0.7
    VAL_RATIO = 0.15
    TEST_RATIO = 0.15

    # Minimum data points required
    MIN_DATA_POINTS = 500

    # Cross-validation folds
    CV_FOLDS = 5

    # Random seed for reproducibility
    RANDOM_SEED = 42

# Prediction Configuration
class PredictionConfig:
    """Configuration for real-time predictions."""

    # Default prediction horizon
    DEFAULT_HOURS_AHEAD = 6

    # Confidence threshold
    CONFIDENCE_THRESHOLD = 0.7

    # Model update frequency (hours)
    MODEL_UPDATE_FREQUENCY = 24

    # Cache predictions for this duration (seconds)
    PREDICTION_CACHE_TTL = 300

# Trend thresholds
TREND_INCREASING_THRESHOLD = 10
TREND_DECREASING_THRESHOLD = -10
