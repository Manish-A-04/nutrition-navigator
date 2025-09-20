import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
from config import logger , PREPROCESSED_DATA_PATH , VISUALS_DIR

def visualize_preprocessed_data(input_file=PREPROCESSED_DATA_PATH, output_dir=VISUALS_DIR):
    print("Starting data visualization...")
    logger.info("Starting visualization")
    try:
        logger.info("Loading dataset")
        df = pd.read_csv(input_file)
        logger.info("Dataset loaded successfully")
    except FileNotFoundError:
        logger.error("Dataset not found at the given path")
        print(f"Error: The file {input_file} was not found. Please run data_preprocessing.py first.")
        return

    features = ['calories', 'protein', 'fat', 'carbs', 'fiber', 'sugar', 'sodium']
    
    print("Generating histograms...")
    logger.info("Generating histograms")
    df_for_hist = df[features].clip(upper=df[features].quantile(0.99), axis=1)
    df_for_hist.hist(bins=30, figsize=(15, 10), layout=(3, 3))
    plt.suptitle("Distribution of Core Nutrients (per 100g, top 1% of values clipped)")
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.savefig(os.path.join(output_dir, 'nutrient_distributions.png'))
    plt.close()
    logger.info(f"Histogram saved successfully at {output_dir}")

    print("Generating correlation heatmap...")
    logger.info(f"Generating correlation heatmap")
    df_clipped = df[features].clip(upper=df[features].quantile(0.95), axis=1)
    correlation_matrix = df_clipped.corr()
    plt.figure(figsize=(10, 8))
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt=".2f")
    plt.title('Correlation Matrix of Core Nutrients (top 5% of values clipped)')
    plt.savefig(os.path.join(output_dir, 'nutrient_correlation_heatmap.png'))
    plt.close()
    logger.info(f"Correlation heatmap saved successfully at {output_dir}")

    print("Generating pair plot...")
    logger.info("Generating pair plot")
    pairplot_sample = df[features].sample(n=min(500, len(df)), random_state=42)
    sns.pairplot(pairplot_sample)
    plt.suptitle("Pair Plot of Core Nutrients (Sample of 500 foods)", y=1.02)
    plt.savefig(os.path.join(output_dir, 'nutrient_pairplot.png'))
    plt.close()
    logger.info(f"Pairplot saved successfully at {output_dir}")

    logger.info("Visualization completed successfully")
    
if __name__ == "__main__":
    visualize_preprocessed_data()