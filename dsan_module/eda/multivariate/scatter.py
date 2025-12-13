import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

def scatter(df, x_feature, y_feature, x_axis="X", y_axis="Y", title=""):
    """
    Create a scatter plot between two features in the dataframe.

    Parameters:
    df (pd.DataFrame): The input dataframe containing the data.
    x_feature (str): The name of the feature to be plotted on the x-axis.
    y_feature (str): The name of the feature to be plotted on the y-axis.

    Returns:
    None: Displays the scatter plot.
    """
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x=x_feature, y=y_feature)
    plt.title(title)
    plt.xlabel(x_axis)
    plt.ylabel(y_axis)
    plt.show()
    return None