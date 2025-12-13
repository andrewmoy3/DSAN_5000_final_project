
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_samples, silhouette_score
from sklearn.cluster import DBSCAN
from sklearn.manifold import TSNE
from sklearn.cluster import AgglomerativeClustering

import matplotlib.cm as cm

from dsan_module.usl.dim_reduction import tsne as usl_tsne

def kmeans(df, n_clusters=4, title=""):
    X = df.values
    X_scaled = StandardScaler().fit_transform(X)

    kmeans = KMeans(n_clusters=n_clusters, random_state=0, n_init='auto')
    labels = kmeans.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)
    print("Silhouette Score:", score)

    usl_tsne(df, perplexity=30, n_clusters=n_clusters, title="KMeans t-SNE Plot - " + title)

    return labels

def plot_solar_shapes(df_original, labels, title=""):
    # add labels to df_solar
    df_original['cluster'] = labels

    hour_cols = [f'solar_generation_mwh_{i}' for i in range(24)]

    plt.figure(figsize=(10,6))
    for k in np.unique(labels):
        centroid = df_original[labels == k][hour_cols].mean(axis=0)
        plt.plot(range(24), centroid, label=f"Cluster {k}", linewidth=2)

    plt.title(title)
    plt.xlabel("Hour")
    plt.ylabel("Solar Generation")
    plt.legend()
    plt.grid(True)
    plt.show()

def plot_elbow(X, max_k=12, title="Elbow Plot"):
    inertias = []
    K_values = list(range(1, max_k+1))

    for k in K_values:
        kmeans = KMeans(n_clusters=k, random_state=0, n_init='auto')
        kmeans.fit(X)
        inertias.append(kmeans.inertia_)

    plt.figure(figsize=(8, 6))
    plt.plot(K_values, inertias, 'o-', linewidth=2)
    plt.xlabel("Number of Clusters (k)")
    plt.ylabel("Inertia (Within-Cluster Sum of Squares)")
    plt.title(title)
    plt.grid(True)
    plt.xticks(K_values)
    plt.show()

def dbscan(df, eps=0.5, min_samples=5, title="DBSCAN Clustering"):
    X = df.values
    X_scaled = StandardScaler().fit_transform(X)

    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    labels = dbscan.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)
    print("Silhouette Score:", score)
    
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    print("Estimated number of clusters:", n_clusters)

    return labels, n_clusters

def hierarchical_clustering(df, n_clusters=4, title="Hierarchical Clustering"):
    X = df.values
    X_scaled = StandardScaler().fit_transform(X)

    hierarchical = AgglomerativeClustering(n_clusters=n_clusters,  linkage='ward')
    labels = hierarchical.fit_predict(X_scaled)

    return labels

def silhouette_vis(X, num_clusters, labels):
    X = np.asarray(X)
    for n_clusters in num_clusters:
        fig, (ax1, ax2) = plt.subplots(1, 2)
        fig.set_size_inches(18, 7)
        ax1.set_xlim([-0.1, 1])
        ax1.set_ylim([0, len(X) + (n_clusters + 1) * 10])

        silhouette_avg = silhouette_score(X, labels)
        print(
            "For n_clusters =",
            n_clusters,
            "The average silhouette_score is :",
            silhouette_avg,
        )

        sample_silhouette_values = silhouette_samples(X, labels)

        y_lower = 10
        for i in range(n_clusters):
            ith_cluster_silhouette_values = sample_silhouette_values[labels == i]

            ith_cluster_silhouette_values.sort()

            size_cluster_i = ith_cluster_silhouette_values.shape[0]
            y_upper = y_lower + size_cluster_i

            color = cm.nipy_spectral(float(i) / n_clusters)
            ax1.fill_betweenx(
                np.arange(y_lower, y_upper),
                0,
                ith_cluster_silhouette_values,
                facecolor=color,
                edgecolor=color,
                alpha=0.7,
            )

            # Label the silhouette plots with their cluster numbers at the middle
            ax1.text(-0.05, y_lower + 0.5 * size_cluster_i, str(i))

            # Compute the new y_lower for next plot
            y_lower = y_upper + 10  # 10 for the 0 samples

        ax1.set_title("The silhouette plot for the various clusters.")
        ax1.set_xlabel("The silhouette coefficient values")
        ax1.set_ylabel("Cluster label")

        # The vertical line for average silhouette score of all the values
        ax1.axvline(x=silhouette_avg, color="red", linestyle="--")

        ax1.set_yticks([])  # Clear the yaxis labels / ticks
        ax1.set_xticks([-0.1, 0, 0.2, 0.4, 0.6, 0.8, 1])

        # 2nd Plot showing the actual clusters formed
        colors = cm.nipy_spectral(labels.astype(float) / n_clusters)
        ax2.scatter(
            X[:, 0], X[:, 1], marker=".", s=30, lw=0, alpha=0.7, c=colors, edgecolor="k"
        )

        # Labeling the clusters
        # centers = clusterer.cluster_centers_
        # # Draw white circles at cluster centers
        # ax2.scatter(
        #     centers[:, 0],
        #     centers[:, 1],
        #     marker="o",
        #     c="white",
        #     alpha=1,
        #     s=200,
        #     edgecolor="k",
        # )

        # for i, c in enumerate(centers):
        #     ax2.scatter(c[0], c[1], marker="$%d$" % i, alpha=1, s=50, edgecolor="k")

        ax2.set_title("The visualization of the clustered data.")
        ax2.set_xlabel("Feature space for the 1st feature")
        ax2.set_ylabel("Feature space for the 2nd feature")

        plt.suptitle(
            "Silhouette analysis for KMeans clustering on sample data with n_clusters = %d"
            % n_clusters,
            fontsize=14,
            fontweight="bold",
        )

    plt.show()