# ML Service - AQI Prediction Engine

Machine learning models for short-term AQI prediction (6-24 hours ahead).

## Features

- **Time-series forecasting** with multiple model options
- **LSTM Neural Network** for sequence prediction
- **Random Forest Regressor** for feature-based prediction
- **Linear Regression** baseline model
- **Model comparison** and ensemble predictions
- **Feature engineering** from historical AQI data

## Tech Stack

- Python 3.10+
- scikit-learn
- TensorFlow/Keras
- pandas, numpy
- joblib (model persistence)

## Project Structure

```
ml-service/
├── models/
│   ├── lstm_model.py         # LSTM neural network
│   ├── random_forest.py      # Random Forest regressor
│   ├── linear_regression.py  # Baseline linear model
│   └── ensemble.py           # Model ensemble
├── preprocessing/
│   ├── data_loader.py        # Load data from Supabase
│   ├── feature_engineering.py # Create features for ML
│   └── scalers.py            # Normalization utilities
├── training/
│   ├── train.py              # Training pipeline
│   └── evaluate.py           # Model evaluation
├── prediction/
│   ├── predictor.py          # Real-time prediction service
│   └── api_integration.py    # FastAPI integration
├── saved_models/             # Trained model files
├── notebooks/                # Jupyter notebooks for experimentation
├── requirements.txt
└── config.py
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Train models
python training/train.py

# Run prediction service
python prediction/predictor.py

# Test predictions
python -m prediction.predictor --location_id loc_001 --hours 6
```

## Model Performance Targets

| Model | Target MAE | Target RMSE |
|-------|------------|-------------|
| Linear Regression | < 15 | < 20 |
| Random Forest | < 12 | < 16 |
| LSTM | < 10 | < 14 |

## API Integration

The trained models integrate with the FastAPI backend via:

```python
from ml_service.prediction.predictor import AQIPredictor

predictor = AQIPredictor(model_path="saved_models/best_model.pkl")
prediction = predictor.predict(location_id="loc_001", hours_ahead=6)
```
