import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
    

def histogram(df, feature, bins=30, x_axis="", title=""):
    """
    Plots a histogram for a specified feature in the DataFrame.

    Parameters:
    df (pd.DataFrame): The input DataFrame containing the feature to plot.
    feature (str): The feature/column name to plot the histogram for.
    bins (int): Number of bins for the histogram.
    x_axis (str): Label for the x-axis.
    title (str): Title of the histogram.

    Returns:
    None
    """
    plt.figure(figsize=(10, 6))
    sns.histplot(data=df, x=feature, bins=bins, kde=True)
    plt.title(title)
    plt.xlabel(x_axis)
    plt.ylabel("Frequency")
    plt.show()
    return None