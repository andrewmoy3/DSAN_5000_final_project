
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def correlation_matrix(df, title='', method='pearson'):
    """
    Plots a correlation matrix heatmap for the given DataFrame.

    Parameters:
    df (pd.DataFrame): The input DataFrame containing numerical features.
    method (str): The correlation method to use ('pearson', 'spearman', 'kendall').

    Returns:
    None
    """
    corr = df.corr(method=method)
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap='coolwarm', square=True, cbar_kws={"shrink": .8})
    plt.title(title)
    plt.show()