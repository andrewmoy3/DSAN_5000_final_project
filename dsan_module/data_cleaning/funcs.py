import pandas as pd
import time

def remove_missing_and_duplicate_rows(df):
    """
    removes duplicate rows and rows with missing values from the dataframe
    """

    start = time.time()
    # Remove duplicates
    pre = len(df)
    df = df.drop_duplicates()
    print(pre - len(df), "duplicates removed")

    # Remove rows with missing values
    pre = len(df)
    df = df.dropna()
    print(pre - len(df), "rows with missing values removed")
    
    print("Removing duplicates and missing values took", time.time() - start, "seconds")
    return df


# Vectorize columns 0 through 23 into a single column
    
