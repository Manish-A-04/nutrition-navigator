import pandas as pd
import ast
from config import logger , PREPROCESSED_DATA_PATH , RAW_DATA_PATH

def preprocess_data(input_file=RAW_DATA_PATH, output_file=PREPROCESSED_DATA_PATH):
    print("Starting data preprocessing...")
    logger.info("Preprocessing has started successfully")
    try:
        logger.info("Loading dataset")
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: The file {input_file} was not found. Please run data_acquisition.py first.")
        logger.error("Dataset is not acquired")
        return
    logger.info("Dataset loaded successfully")
    nutrient_map = {
        'calories': 'Energy',
        'protein': 'Protein',
        'fat': 'Total lipid (fat)',
        'carbs': 'Carbohydrate, by difference',
        'fiber': 'Fiber, total dietary',
        'sugar': 'Total Sugars',
        'sodium': 'Sodium, Na'
    }

    processed_data = []

    for _, row in df.iterrows():
        try:
            nutrients_list = ast.literal_eval(row['foodNutrients'])
        except (ValueError, SyntaxError):
            continue

        food_details = {
            'fdcId': row['fdcId'],
            'description': row['description'],
            'dataType': row['dataType']
        }
        
        temp_nutrients = {}
        for nutrient in nutrients_list:
            if isinstance(nutrient, dict) and 'name' in nutrient and 'amount' in nutrient:
                temp_nutrients[nutrient['name']] = nutrient.get('amount', 0)

        is_valid = True
        for col_name, nutrient_name in nutrient_map.items():
            value = temp_nutrients.get(nutrient_name)
            if value is not None:
                food_details[col_name] = value
            else:
                is_valid = False
                break
        
        if is_valid:
            processed_data.append(food_details)

    processed_df = pd.DataFrame(processed_data)

    processed_df = processed_df.dropna() 
    
    for col in nutrient_map.keys():
        processed_df[col] = pd.to_numeric(processed_df[col], errors='coerce')

    processed_df = processed_df.dropna() 

    if processed_df.empty:
        logger.error("Preprocessing failed")
        print("Preprocessing resulted in an empty DataFrame. Check the raw data and nutrient map.")
    else:
        processed_df.to_csv(output_file, index=False)
        logger.info("Preprocessing complete successfully")
        print(f"Preprocessing complete. Processed data saved to {output_file}")

if __name__ == "__main__":
    preprocess_data()