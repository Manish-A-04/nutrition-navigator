import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt
from config import logger , PREPROCESSED_DATA_PATH , VISUALS_DIR
import os

def plot_3d(df , optimal_k , output_dir):
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection='3d')
    scatter = ax.scatter(df['calories'], df['protein'], df['fat'], c=df['cluster'], cmap='viridis', s=10)
    
    ax.set_title(f'3D Scatter Plot of Clusters (k={optimal_k})')
    ax.set_xlabel('Calories')
    ax.set_ylabel('Protein')
    ax.set_zlabel('Fat')
    
    legend = ax.legend(*scatter.legend_elements(), title="Clusters")
    ax.add_artist(legend)
    
    plt.savefig(os.path.join(output_dir, f'3d_cluster_visualization_k{optimal_k}.png'))
    plt.close()
    print(f"3D cluster visualization saved.")

def plot_elbow(k_range , inertias , output_dir):
    plt.figure(figsize=(10, 5))
    plt.plot(k_range, inertias, 'bo-')
    plt.xlabel('Number of clusters (k)')
    plt.ylabel('Inertia')
    plt.title('Elbow Method for Optimal k')
    plt.grid(True)
    plt.savefig(os.path.join(output_dir, 'kmeans_elbow_plot.png'))
    plt.close()
    print("Elbow method plot saved.")

def plot_silhouette(k_range , silhouette_scores , output_dir):
    plt.figure(figsize=(10, 5))
    plt.plot(k_range, silhouette_scores, 'go-')
    plt.xlabel('Number of clusters (k)')
    plt.ylabel('Silhouette Score')
    plt.title('Silhouette Scores for Optimal k')
    plt.grid(True)
    plt.savefig(os.path.join(output_dir, 'kmeans_silhouette_plot.png'))
    plt.close()
    print("Silhouette score plot saved.")

def tune_kmeans_hyperparameters(input_file=PREPROCESSED_DATA_PATH, output_dir=VISUALS_DIR):
    print("Starting hyperparameter tuning for KMeans...")
    logger.info("Starting hyperparameter tuning for KMeans")
    try:
        logger.info("Loading preprocessed dataset")
        df = pd.read_csv(input_file)
        logger.info("Dataset loaded successfully")
    except FileNotFoundError:
        logger.error("The dataset is not found at the given path")
        print(f"Error: The file {input_file} was not found. Please run data_preprocessing.py first.")
        return

    features = ['calories', 'protein', 'fat', 'carbs', 'fiber', 'sugar', 'sodium']
    X = df[features].dropna()

    logger.info("Scaling the features")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    k_range = range(2, 21)
    inertias = []
    silhouette_scores = []

    print("Calculating inertia and silhouette scores for k in [2, 20]...")
    logger.info(f"Estimating silhouette score and inertia for k in range {k_range[0]} : {k_range[-1]}")
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(X_scaled)
        inertias.append(kmeans.inertia_)
        silhouette_scores.append(silhouette_score(X_scaled, kmeans.labels_))

    logger.info("Plotting elbow plot")
    plot_elbow(k_range = k_range , inertias=inertias , output_dir=output_dir)
    logger.info(f"Elbow plot has been successfully saved at {output_dir}")
    logger.info("Plotting silhouette score")
    plot_silhouette(k_range = k_range , silhouette_scores=silhouette_scores , output_dir=output_dir)
    logger.info(f"Silhouette plot has been saved at {output_dir}")

    optimal_k = k_range[silhouette_scores.index(max(silhouette_scores))]
    print(f"\nOptimal number of clusters based on silhouette score: {optimal_k}")

    print(f"Visualizing clusters for k={optimal_k}...")
    kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X_scaled)
    logger.info("Creating 3d plot based on the optimal clusters identified")
    plot_3d(df=df , optimal_k = optimal_k , output_dir=output_dir)
    logger.info(f"The 3d plot has been successfully saved at {output_dir}")
    logger.info("Hyperparameter tuning has been executed successfully")
    return optimal_k

if __name__ == "__main__":
    optimal_clusters = tune_kmeans_hyperparameters()
    print(f"The optimal clusters estimated is {optimal_clusters} but make sure to check the graph for accurate description.")
    