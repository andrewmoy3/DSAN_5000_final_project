import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

def boxplot(df, x_feature, x_axis="", title=""):
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x=x_feature)
    plt.title(title)
    plt.xlabel(x_axis)
    plt.show()
    return None

def multi_boxplot(df, x_features, x_axis="", title=""):
    plt.figure(figsize=(12, 6))
    sns.boxplot(data=df[x_features])
    plt.xticks(rotation=90)
    plt.title(title)
    plt.ylabel("Value")
    plt.xlabel("Metrics")
    plt.show()
