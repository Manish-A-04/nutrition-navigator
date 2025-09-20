import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from config import logger , PREPROCESSED_DATA_PATH , CLUSTERED_DATA_PATH

def perform_clustering(input_file=PREPROCESSED_DATA_PATH, output_file=CLUSTERED_DATA_PATH, n_clusters=11):
    print("Performing food clustering...")
    logger.info("Starting food clustering")
    try:
        logger.info("Loading dataframe ")
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        logger.error("The dataset is not preprocessed")
        print(f"Error: The file {input_file} was not found. Please run data_preprocessing.py first.")
        return
        
    if df.empty:
        logger.error("dataset is empty")
        print("Cannot perform clustering on an empty DataFrame.")
        return

    features = ['calories', 'protein', 'fat', 'carbs', 'fiber', 'sugar', 'sodium']
    X = df[features]

    logger.info("Scaling the features")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    logger.info("Clustering on the dataset")
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X_scaled)

    df.to_csv(output_file, index=False)
    print(f"Clustering complete. Clustered data saved to {output_file}")
    logger.info("Clustering completed successfully")
if __name__ == "__main__":
    perform_clustering()