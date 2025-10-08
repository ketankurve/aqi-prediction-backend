import pickle
import pandas as pd
from pydantic import BaseModel, Field

# Defines the expected input structure for a prediction request.
# This ensures data validation and provides clear API documentation.
class PredictionInput(BaseModel):
    pm25: float = Field(..., description="Particulate Matter 2.5 (μg/m³)")
    pm10: float = Field(..., description="Particulate Matter 10 (μg/m³)")
    o3: float = Field(..., description="Ozone (μg/m³)")
    no2: float = Field(..., description="Nitrogen Dioxide (μg/m³)")
    so2: float = Field(..., description="Sulphur Dioxide (μg/m³)")
    co: float = Field(..., description="Carbon Monoxide (μg/m³)")


    class Config:
        # Provides an example payload in the API documentation.
        json_schema_extra = {
            "example": {
                "pm25": 232,
                "pm10": 138,
                "o3": 61,
                "no2": 198,
                "so2": 12,
                "co": 51,
            }
        }

# --- Model Loading ---
MODEL_PATH = "model.pkl"
model = None

# Attempt to load the pre-trained model when the application starts.
try:
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    print("Machine learning model loaded successfully.")
except FileNotFoundError:
    print(f"WARNING: Model file not found at '{MODEL_PATH}'. Prediction endpoint will be disabled.")
    model = None
except Exception as e:
    print(f"ERROR: An unexpected error occurred while loading the model: {e}")
    model = None


def predict_aqi(input_data: PredictionInput) -> float:
    """
    Takes validated sensor data and returns a predicted AQI value.
    """
    if model is None:
        return -1.0 # Return an error code if the model isn't loaded

    # Convert the Pydantic model to a pandas DataFrame for the model
    input_df = pd.DataFrame([input_data.model_dump()])
    
    # IMPORTANT: Ensure this column order exactly matches the model's training data.
    feature_order = ['pm25', 'pm10', 'o3', 'no2', 'so2', 'co']
    input_df = input_df[feature_order]
    
    # Make the prediction
    prediction = model.predict(input_df)
    
    # Return the first (and only) prediction as a float
    return float(prediction[0])
