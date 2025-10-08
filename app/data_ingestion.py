import os
from datetime import datetime
import motor.motor_asyncio
import requests
from dotenv import load_dotenv

load_dotenv()

# --- Database Connection ---
MONGO_DETAILS = os.getenv("MONGO_DETAILS")
DATABASE_NAME = os.getenv("DATABASE_NAME")
client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_DETAILS)
database = client[DATABASE_NAME]
air_quality_collection = database.get_collection("air_quality_ts")

# --- WAQI API Configuration ---
AQI_API_URL = os.getenv("AQI_API_URL")
AQI_API_KEY = os.getenv("AQI_API_KEY")

async def ingest_data_for_city(city: str):
    if not AQI_API_KEY:
        return {"error": "WAQI API Key is not configured in .env file."}

    api_endpoint = f"{AQI_API_URL}/{city}/?token={AQI_API_KEY}"

    try:
        response = requests.get(api_endpoint)
        response.raise_for_status()

        response_data = response.json()
        if response_data.get("status") != "ok":
            return {"error": f"API returned an error for '{city}': {response_data.get('data')}"}

        data = response_data.get("data", {})
        iaqi = data.get("iaqi", {})

        parsed_data = {
            "timestamp": datetime.utcnow(),
            "metadata": {
                "city": data.get("city", {}).get("name"),
                "station_geo": data.get("city", {}).get("geo"),
            },
            "aqi": data.get("aqi"),
            "pm25": iaqi.get("pm25", {}).get("v"),
            "pm10": iaqi.get("pm10", {}).get("v"),
            "o3": iaqi.get("o3", {}).get("v"),
            "no2": iaqi.get("no2", {}).get("v"),
            "so2": iaqi.get("so2", {}).get("v"),
            "co": iaqi.get("co", {}).get("v"),
            "last_api_update": data.get("time", {}).get("s")
        }

        await air_quality_collection.insert_one(parsed_data)
        # Convert ObjectId to string for the JSON response
        parsed_data["_id"] = str(parsed_data["_id"])
        return parsed_data

    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to fetch data from external API: {e}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred during data ingestion: {e}"}


async def retrieve_historical_data(city: str, limit: int = 100):
    # Query for a partial, case-insensitive match on the city name
    query = {"metadata.city": {"$regex": city, "$options": "i"}}
    cursor = air_quality_collection.find(query).sort("timestamp", -1).limit(limit)
    results = await cursor.to_list(length=limit)
    for doc in results:
        doc["_id"] = str(doc["_id"])
    return results