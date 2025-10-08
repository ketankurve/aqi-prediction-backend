import requests
import time
import json

# --- CONFIGURATION ---
API_BASE_URL = "http://127.0.0.1:8000"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0dXNlciIsImV4cCI6MTc1OTkzMDAyNn0.X3MPE98gUiGn0HRzCqWxRzUglrXeKk2e1Hzod_nACIo"
# Expanded list of over 50 Tier-1 and Tier-2 Indian cities for a diverse dataset.
CITIES_TO_TRACK = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Ahmedabad", "Chennai", "Kolkata",
    "Pune", "Jaipur", "Lucknow", "Kanpur", "Nagpur", "Thane",
    "Bhopal", "Patna", "Ghaziabad", "Ludhiana", "Agra", "Nashik", "Faridabad", 
    "Meerut", "Varanasi",
    "Srinagar", "Aurangabad", "Amritsar", "Allahabad",
    "Howrah", "Coimbatore", "Jabalpur", "Gwalior", "Vijayawada", "Jodhpur",
    "Madurai", "Raipur", "Kota", "Guwahati", "Chandigarh", "Solapur",
    "Bareilly", "Tiruppur", "Gurgaon", "Jalandhar", "Dehradun", "Noida", "Jamshedpur", 
    "Moradabad", "Bikaner", "Amravati", "Nanded", "Kolhapur", "Ajmer", "Ujjain", "Jammu",
    "Shimla", "Agartala", "Ranipet", "Silchar", "Dibrugarh", "Itanagar", "Gangtok", "Aizawl", 
    "Kohima", "Imphal", "Shillong", "Port Blair", "Panaji", "Thiruvananthapuram", "Kochi", "Calicut"
]  

DELAY_BETWEEN_REQUESTS = 2  # seconds

# --- SCRIPT LOGIC ---
def get_auth_headers():
    if "PASTE" in AUTH_TOKEN:
        raise ValueError("Please update the AUTH_TOKEN with a valid JWT from your API.")
    return {"Authorization": f"Bearer {AUTH_TOKEN}"}

def collect_data_once():
    print(f"--- Starting data collection cycle at {time.ctime()} ---")
    headers = get_auth_headers()
    successful_collections = 0
    
    for city in CITIES_TO_TRACK:
        ingest_url = f"{API_BASE_URL}/api/v1/ingest/{city}"
        print(f"Requesting data for {city}...")
        
        try:
            response = requests.post(ingest_url, headers=headers, timeout=30)
            if response.status_code == 200:
                response_data = response.json().get('ingested_data', {})
                if response_data and response_data.get('aqi') is not None:
                    successful_collections += 1
                    print(f"  SUCCESS: Data for {city} ingested (AQI: {response_data.get('aqi')}).")
                else:
                    print(f"  INFO: API success for {city}, but no AQI data returned.")
            else:
                print(f"  ERROR: Failed to ingest data for {city}. Status Code: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"  CRITICAL ERROR: Could not connect to the API for city {city}. Details: {e}")
        
        time.sleep(DELAY_BETWEEN_REQUESTS)
    
    print(f"\n--- Cycle complete. Collected {successful_collections}/{len(CITIES_TO_TRACK)} new data points. ---")

if __name__== "__main__":
    print("Starting automatic data collector for all Indian cities.")
    number_of_cycles = 10 
    
    for i in range(number_of_cycles):
        print(f"\n>>> Starting Cycle {i+1} of {number_of_cycles}...")
        collect_data_once()
        if i < number_of_cycles - 1:
            cycle_wait_time = 300  # 5 minutes
            print(f">>> Waiting {cycle_wait_time} seconds before next cycle.")
            time.sleep(cycle_wait_time)

    print("\n\nAll data collection cycles are complete.")
    print("Your database is now populated with a large dataset, ready for export.")