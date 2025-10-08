import pickle
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

def create_and_save_dummy_model():
    """
    Creates a simple dummy model and saves it as model.pkl.
    This allows the prediction endpoint to function before a real model is trained.
    """
    # Create dummy data that resembles the features the model expects.
    dummy_data = {
        'pm25': [50, 150, 75, 200, 250],
        'pm10': [80, 250, 120, 300, 350],
        'o3': [30, 60, 45, 70, 80],
        'no2': [20, 40, 25, 55, 60],
        'so2': [10, 25, 15, 35, 40],
        'co': [0.5, 1.2, 0.8, 1.5, 2.0]
    }
    # Corresponding dummy AQI target values.
    dummy_target = [70, 180, 110, 250, 310] # Corrected to match the number of samples in dummy_data

    X = pd.DataFrame(dummy_data)
    y = dummy_target

    # Initialize and train a simple RandomForest model.
    model = RandomForestRegressor(n_estimators=10, random_state=42)
    model.fit(X, y)

    # Save the trained model to a file named 'model.pkl'.
    with open("model.pkl", "wb") as f:
        pickle.dump(model, f)
    
    print("Dummy model 'model.pkl' created successfully in the project root.")

if __name__ == "__main__":
    create_and_save_dummy_model()