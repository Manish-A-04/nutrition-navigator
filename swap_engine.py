from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
from config import logger

def find_precise_swap(food_name, df, priority='Reduce Calories'):
    logger.info("Swap engine has been initiated")
    features = ['calories', 'protein', 'fat', 'carbs', 'fiber', 'sugar', 'sodium']
    try:
        original_food_series = df[df['description'].str.contains(food_name, case=False, na=False)]
        if original_food_series.empty:
            return None, None, f"Food '{food_name}' not found."
        original_food = original_food_series.iloc[0]
    except (IndexError, KeyError):
        return None, None, f"Food '{food_name}' not found."

    metric_map = {
        'Reduce Calories': ('calories', 0.75), 
        'Reduce Sugar': ('sugar', 0.70),     
        'Reduce Sodium': ('sodium', 0.75),    
        'Reduce Fat': ('fat', 0.75),          
        'Increase Protein': ('protein', 1.50), 
        'Increase Fiber': ('fiber', 1.75)     
    }
    
    metric, threshold = metric_map[priority]
    if 'Increase' in priority:
        candidates = df[df[metric] >= original_food[metric] * threshold].copy()
    else:
        candidates = df[df[metric] <= original_food[metric] * threshold].copy()

    candidates = candidates[candidates['description'] != original_food['description']]

    if len(candidates) < 1:
        return original_food, None, f"No foods found with a significant enough improvement for '{priority}'."

    scaler = StandardScaler()
    candidate_X_scaled = scaler.fit_transform(candidates[features])

    nn = NearestNeighbors(n_neighbors=1, algorithm='ball_tree')
    nn.fit(candidate_X_scaled)
    
    original_food_vector = scaler.transform(original_food[features].values.reshape(1, -1))
    
    distances, indices = nn.kneighbors(original_food_vector)
    
    if distances[0][0] > 3.0: 
        return original_food, None, "Found healthier options, but none were a close nutritional match to the original."

    best_swap_index = candidates.index[indices[0][0]]
    best_swap = df.loc[best_swap_index]
    logger.info("Swap engine executed successfully")
    return original_food, best_swap, None