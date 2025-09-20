import requests
import pandas as pd
from dotenv import load_dotenv
import os
from config import logger , RAW_DATA_PATH

load_dotenv()
API_KEY = os.getenv("API_KEY")

if not API_KEY:
    logger.info("API_KEY is not defined in the environmental variables")
    print("Your API_KEY is missing in environmental variables , so recheck it")

def get_foods_by_page(page_number=1, page_size=200):
    url = f"https://api.nal.usda.gov/fdc/v1/foods/list?api_key={API_KEY}&pageSize={page_size}&pageNumber={page_number}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error fetching data: {response.status_code}")
        return None

def get_all_foods(num_pages=5):
    all_foods = []
    for i in range(1, num_pages + 1):
        print(f"Fetching page {i}...")
        data = get_foods_by_page(page_number=i)
        if data:
            all_foods.extend(data)
    return all_foods

if __name__ == "__main__":
    
    foods_data = get_all_foods(num_pages=12)
    if foods_data:
        df = pd.DataFrame(foods_data)
        df.to_csv(RAW_DATA_PATH, index=False)
        