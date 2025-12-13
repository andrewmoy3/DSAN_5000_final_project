import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans

def pca(df, n_components=0):
    """ 
    performs PCA on numerical columns of the dataframe
    Uses specified number of components
    Scales data before performing PCA
    Returns the fitted PCA object
    """
    X = df.select_dtypes(include=['number']).dropna()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    if n_components == 0:
        n_components = min(X_scaled.shape[0], X_scaled.shape[1])
    
    pca = PCA(n_components=n_components) 
    pca.fit(X_scaled)

    return pca

def scree_plot(pca, title=''):
    plt.plot(range(1, len(pca.explained_variance_ratio_)+1), 
            pca.explained_variance_ratio_, marker='o')
    plt.xlabel("Principal Component")
    plt.ylabel("Explained Variance Ratio")
    plt.title(title)
    plt.grid(True)
    plt.show()

def plot_loadings(pca, feature_names, pc_index=1, title=''):
    loadings = pca.components_[pc_index - 1]
    plt.bar(feature_names, loadings)
    plt.xlabel("Features")
    plt.ylabel("Loadings")
    plt.title(title)
    plt.xticks(rotation=90)
    plt.grid(True)
    plt.show()

def plot_pc_vs_time(df, pc_index=1, date_col='date', title=''):
    plt.figure(figsize=(12,6))
    plt.plot(df[date_col], df[f'PC{pc_index}'], marker='o')
    plt.xlabel("Date")
    plt.ylabel(f'PC{pc_index}')
    plt.title(title)
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.show()

def tsne(df, perplexity=30, n_clusters=5, title=""):
    scaler = StandardScaler()
    X = scaler.fit_transform(df)

    labels = KMeans(n_clusters=n_clusters, random_state=0).fit_predict(X)
    
    X_embedded = TSNE(n_components=2, learning_rate='auto',init='random', perplexity=perplexity).fit_transform(X)


    plt.figure(figsize=(8,6))
    scatter = plt.scatter(X_embedded[:,0], X_embedded[:,1], c=labels, cmap='tab10', s=10)
    plt.colorbar(scatter, label='Cluster')
    plt.title(title)
    plt.xlabel("t-SNE 1")
    plt.ylabel("t-SNE 2")
    plt.grid(True)
    plt.show()