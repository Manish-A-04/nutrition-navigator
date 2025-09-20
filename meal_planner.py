import pandas as pd
from pulp import LpProblem, LpVariable, lpSum, LpMinimize, PULP_CBC_CMD
from config import logger

def generate_robust_meal_plan(df, target_calories=2000, target_protein=100, target_fat=70, target_carbs=250, target_fiber=30):
    logger.info("Meal planner has been initiated")
    sample_df = df.groupby('cluster').apply(lambda x: x.sample(min(len(x), 25))).reset_index(drop=True)
    sample_df = sample_df[sample_df['calories'] > 0] 

    prob = LpProblem("RobustMealPlan", LpMinimize)

    food_vars = LpVariable.dicts("Food", sample_df.index, lowBound=0, upBound=3.5, cat='Continuous')

    calories_over = LpVariable("CaloriesOver", lowBound=0)
    calories_under = LpVariable("CaloriesUnder", lowBound=0)
    protein_over = LpVariable("ProteinOver", lowBound=0)
    protein_under = LpVariable("ProteinUnder", lowBound=0)
    fat_over = LpVariable("FatOver", lowBound=0)
    fat_under = LpVariable("FatUnder", lowBound=0)
    carbs_over = LpVariable("CarbsOver", lowBound=0)
    carbs_under = LpVariable("CarbsUnder", lowBound=0)
    
    prob += (
        10 * (calories_over + calories_under) +
        2 * (protein_over + protein_under) +
        1 * (fat_over + fat_under) +
        1 * (carbs_over + carbs_under) +
        0.01 * lpSum([sample_df['sodium'][i] * food_vars[i] for i in sample_df.index])
    ), "Total Penalized Deviation"

    prob += lpSum([sample_df['calories'][i] * food_vars[i] for i in sample_df.index]) + calories_under - calories_over == target_calories
    prob += lpSum([sample_df['protein'][i] * food_vars[i] for i in sample_df.index]) + protein_under - protein_over == target_protein
    prob += lpSum([sample_df['fat'][i] * food_vars[i] for i in sample_df.index]) + fat_under - fat_over == target_fat
    prob += lpSum([sample_df['carbs'][i] * food_vars[i] for i in sample_df.index]) + carbs_under - carbs_over == target_carbs

    prob += lpSum([sample_df['fiber'][i] * food_vars[i] for i in sample_df.index]) >= target_fiber

    prob.solve(PULP_CBC_CMD(msg=0))

    meal_plan = []
    total_nutrients = { "calories": 0, "protein": 0, "fat": 0, "carbs": 0, "fiber": 0, "sodium": 0 }

    if prob.status == 1:
        for i in sample_df.index:
            if food_vars[i].varValue > 0:
                quantity_grams = round(food_vars[i].varValue * 100)
                if quantity_grams > 10: 
                    meal_plan.append((sample_df['description'][i], quantity_grams))
                    for nutrient in total_nutrients:
                        total_nutrients[nutrient] += sample_df[nutrient][i] * food_vars[i].varValue
        
        for key in total_nutrients:
            total_nutrients[key] = round(total_nutrients[key])
    logger.info("Meal planner executed successfully")
    return meal_plan, total_nutrients
