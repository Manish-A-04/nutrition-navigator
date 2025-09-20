from data_acquisition import get_all_foods
from data_preprocessing import preprocess_data
from food_clustering import perform_clustering
from swap_engine import find_precise_swap
from meal_planner import generate_robust_meal_plan
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from config import logger , CLUSTERED_DATA_PATH , RAW_DATA_PATH

def create_radar_chart(stats, name):
    logger.info("Creating radar chart")
    theta = ['Calories', 'Protein', 'Fat', 'Carbs', 'Sugar', 'Sodium']
    max_values = [800, 50, 50, 100, 50, 1000]
    scaled_values = [min(100, (s / m) * 100) for s, m in zip(stats, max_values)]
    fig = go.Figure(go.Scatterpolar(r=scaled_values, theta=theta, fill='toself', name=name))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), showlegend=False, title=name, height=300)
    logger.info("Radar chart has been created successfully")
    return fig

@st.cache_data
def load_data():
    logger.info("Loading dataset")
    OPTIMAL_K = 11
    if not os.path.exists(CLUSTERED_DATA_PATH):
        logger.info(f"Dataset not found at {CLUSTERED_DATA_PATH}, so setting up")
        with st.spinner("First time setup: Downloading and processing data... This may take a minute."):
            logger.info("Fetching foods from the api")
            raw_data = get_all_foods(num_pages=20)
            if not raw_data: 
                logger.error("Failed to fetch the data")
                st.error("Failed to download data.")
                return None
            logger.info("Dataset is successfully created")
            pd.DataFrame(raw_data).to_csv(RAW_DATA_PATH, index=False)
            logger.info(f"Dataset is stored at {RAW_DATA_PATH}")
            preprocess_data()
            perform_clustering(n_clusters=OPTIMAL_K)
            logger.info("Initial setup completed successfully")
    try:
        logger.info("Loading clustered dataset ")
        return pd.read_csv(CLUSTERED_DATA_PATH)
    except FileNotFoundError:
        logger.error(f"Clustered dataset is not found at the path {CLUSTERED_DATA_PATH}")
        st.error(f"Error: Processed file '{CLUSTERED_DATA_PATH}' not found."); return None

st.set_page_config(layout="wide", page_title="Nutrition Navigator")
st.title("Nutrition Navigator")

df = load_data()

if df is not None and not df.empty:
    tab1, tab2, tab3 = st.tabs(["Cluster Explorer", "Meal Swapper", "Meal Planner"])

    with tab1:
        st.header("Explore Food Clusters in 3D")
        st.markdown("Foods are grouped by nutritional similarity. Explore the clusters interactively.")
        df_display = df.copy()
        for col in ['calories', 'protein', 'fat']:
            p99 = df_display[col].quantile(0.99)
            df_display[col] = df_display[col].clip(upper=p99)
        fig_3d = px.scatter_3d(df_display, x='calories', y='protein', z='fat', color='cluster', hover_name='description', title='Interactive 3D View of Food Clusters')
        fig_3d.update_traces(marker=dict(size=3, opacity=0.8))
        fig_3d.update_layout(margin=dict(l=0, r=0, b=0, t=40))
        st.plotly_chart(fig_3d, use_container_width=True)

    with tab2:
        st.header("Meal Swapper")
        st.markdown("Select a food and your primary goal. The engine will find a replacement that is **significantly better** for your goal while being the **closest nutritional match**.")
        
        col1, col2 = st.columns(2)
        with col1:
            food_options = pd.concat([pd.Series([""]), df['description'].sort_values()]).tolist()
            food_to_swap = st.selectbox("Select or type a food to swap:", options=food_options)
        with col2:
            priority = st.selectbox("What is your main goal?", 
                                    ('Reduce Sugar', 'Reduce Calories', 'Reduce Sodium', 'Reduce Fat', 'Increase Protein', 'Increase Fiber'))

        if food_to_swap:
            original_food, swap, message = find_precise_swap(food_to_swap, df, priority)
            
            if message and swap is None: st.warning(message)

            if original_food is not None:
                col_orig, col_swap = st.columns(2)
                with col_orig:
                    st.subheader(f"Your Choice : {original_food['description']}")
                    original_stats = original_food[['calories', 'protein', 'fat', 'carbs', 'sugar', 'sodium']].tolist()
                    st.plotly_chart(create_radar_chart(original_stats, "Original"), use_container_width=True)
                with col_swap:
                    if swap is not None:
                        st.subheader(f"Alternative : {swap['description']}")
                        swap_stats = swap[['calories', 'protein', 'fat', 'carbs', 'sugar', 'sodium']].tolist()
                        st.plotly_chart(create_radar_chart(swap_stats, "Swap"), use_container_width=True)

    with tab3:
        st.header("Meal Planner")
        st.markdown("Set your daily targets. The optimizer will always find the **closest possible meal plan**, even with strict targets, by minimizing deviations.")

        with st.expander("Set Your Daily Targets"):
            calories = st.slider("Target Calories", 1000, 4000, 2000)
            protein = st.slider("Target Protein (g)", 20, 200, 100)
            fat = st.slider("Target Fat (g)", 20, 150, 70)
            carbs = st.slider("Target Carbs (g)", 50, 500, 250)
            fiber = st.slider("Minimum Fiber (g)", 10, 50, 30)

        if st.button("Generate Meal Plan"):
            with st.spinner("Finding the best possible meal plan..."):
                meal_plan, totals = generate_robust_meal_plan(df, calories, protein, fat, carbs, fiber)
                if meal_plan:
                    st.success("Meal plan generated!")
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.subheader("Your Daily Foods")
                        plan_df = pd.DataFrame(meal_plan, columns=['Food', 'Serving (grams)'])
                        st.dataframe(plan_df)
                    with col2:
                        st.subheader("Plan Totals")
                        st.metric("Calories", f"{totals['calories']} / {calories} kcal")
                        st.metric("Protein", f"{totals['protein']} / {protein} g")
                        st.metric("Fat", f"{totals['fat']} / {fat} g")
                        st.metric("Carbs", f"{totals['carbs']} / {carbs} g")
                        st.metric("Fiber", f"{totals['fiber']} / {fiber} g")
                        st.metric("Sodium", f"{totals['sodium']} mg")
                else:
                    logger.error("The meal planner functionality failed")
                    st.error("The planner failed unexpectedly. This may be due to the random food sample. Please try again.")
else:
    st.error("Data could not be loaded. Please ensure API_KEY is configured and you have an internet connection.")