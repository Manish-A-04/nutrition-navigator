
---

# Nutrition Navigator: Smart Swaps & Robust Meal Plans

**A data-driven web application for intelligent food exploration, priority-based nutritional swaps, and resilient meal planning.**

This project leverages the USDA's FoodData Central dataset to provide users with powerful tools to understand and improve their dietary choices. The application is built with a focus on unsupervised learning for food categorization and linear optimization for generating realistic and healthy meal plans.

---


## ✨ Key Features

*   **Interactive 3D Cluster Explorer :** Visualize thousands of food items in a 3D nutritional space, colored by their natural food groups (clusters) discovered through K-Means clustering.
*   **Precise Meal Swaper :** Go beyond simple "healthier" suggestions. Users select a primary goal (e.g., "Reduce Sugar," "Increase Protein"), and the engine finds a replacement that meets a significant improvement threshold while being the closest nutritional match to the original food.
*   **Robust Meal Planner :** Generate realistic daily meal plans that always find a solution. Instead of failing with strict constraints, the linear programming model minimizes the deviation from user-defined targets, ensuring the *best possible plan* is always created.
*   **Comparative Radar Charts :** Instantly compare the nutritional profiles of two foods with intuitive radar charts, making it easy to see the benefits of a suggested swap.

---

## 🛠️ Tech Stack

*   **UI :** Streamlit
*   **Data Manipulation :** Pandas
*   **Machine Learning :** Scikit-learn (KMeans, StandardScaler, NearestNeighbors)
*   **Optimization :** PuLP (Linear Programming)
*   **Data Visualization:** Plotly, Matplotlib, Seaborn
*   **API Interaction :** Requests

---

## 🧠 Methodology

This project is implemented through a multi-stage data science pipeline.

### 1. Data Acquisition & Preprocessing
Food data is fetched from the USDA FoodData Central API. The raw JSON data, particularly the nested `foodNutrients` field, is parsed, cleaned, and normalized to a standard "per 100g" format. 

### 2. Unsupervised Learning: Food Clustering
To understand the natural groupings within the food data, K-Means clustering was applied to the core nutritional vectors (`calories`, `protein`, `fat`, `carbs`, etc.).

*   **Hyperparameter Tuning:** The optimal number of clusters (`k=11`) was determined by analyzing the Elbow Method plot for inertia and, more decisively, the peak Silhouette Score, which measures cluster separation and density.


### 3. Meal Swapper 
The swap engine uses a priority-driven, three-step filtering process:
1.  **Goal Definition:** The user selects a goal (e.g., "Reduce Sugar by at least 30%").
2.  **Candidate Filtering:** The dataset is filtered to create a pool of candidate foods that meet this specific, measurable threshold.
3.  **Similarity Matching:** A k-Nearest Neighbors (k-NN) model is fitted on the candidate pool. It finds the single food within this pool that is nutritionally closest to the user's original selection, ensuring the swap is relevant and not nonsensical .

### 4. Meal Planner (Linear Optimization)
The meal planner is formulated as a linear optimization problem designed for resilience and realism.
*   **Objective:** Instead of a simple solve, the model's objective is to **minimize the sum of weighted deviations from the user's nutritional targets**. Missing the calorie goal incurs a higher penalty than missing a macro goal, guiding the solver to the most practical solution.
*   **Constraints:**
    *   **Variety:** An upper bound is placed on the quantity of any single food item to prevent monotonous plans.
    *   **Diversity:** The solver uses a stratified sample of foods—taking examples from every food cluster—to ensure it has a wide variety of ingredients to build a balanced plan.
    *   **Health:** A minimum fiber requirement is enforced, and the minimization of sodium is included as a secondary objective.

---

## 📁 Project Structure

```
nutrition-navigator/
│
├── .gitignore
├── README.md
├── requirements.txt
├── .env              # Stores USDA API key (must be created by user)
│
├── data_acquisition.py     # Fetches data from the USDA API
├── data_preprocessing.py   # Cleans and structures the raw data
├── visualize_data.py       # Generates EDA plots (histograms, heatmaps)
├── hyperparameter_tuning.py# Script to find the optimal 'k' for KMeans
├── food_clustering.py      # Applies K-Means clustering to the data
├── swap_engine.py          # Contains the logic for the Precision Swap Engine
├── meal_planner.py         # Contains the logic for the Robust Meal Planner
│
└── app.py                  # The main Streamlit web application
```

---

## ⚙️ Setup and Installation

Follow these steps to run the project locally.

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-username/food-nutrition-visualizer.git
    cd food-nutrition-visualizer
    ```

2.  **Create a Virtual Environment**
    It is highly recommended to use a virtual environment to manage dependencies.
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure API Key**
    *   Sign up for a free API key at the [USDA FoodData Central website](https://fdc.nal.usda.gov/api-key-signup.html).
    *   Create a new file in the root directory named `.env`.
    *   Add your API key to this file as follows:
        ```.env
        API_KEY = "YOUR_API_KEY_HERE"
        ```
5. **Intializing directories**
    * Run the `config.py` for setting up the directories .
        ```bash
        python config.py
        ```
---

## ▶️ How to Run

Once the setup is complete, run the Streamlit application from your terminal:

```bash
streamlit run app.py
```

The first time you run the app, it will automatically download the data from the API, preprocess it, and create the cluster model. This may take a few minutes. Subsequent launches will use the cached data and be much faster.

---

## 💡 Future Improvements

*   **User Profiles:** Allow users to save their dietary preferences, allergies, and daily targets.
*   **Cost Optimization:** Add food price data and allow the meal planner to optimize for minimal cost.
*   **Multi-Food Swaps:** Enable swapping of entire meals or recipes.
*   **Deployment:** Dockerize the application for easy deployment on cloud services like Heroku or Streamlit Cloud.

---

## 🙏 Acknowledgements

This project relies on the comprehensive nutritional data provided by the **U.S. Department of Agriculture, Agricultural Research Service**.
*   **Data Source:** FoodData Central, 2024. [fdc.nal.usda.gov](https://fdc.nal.usda.gov)