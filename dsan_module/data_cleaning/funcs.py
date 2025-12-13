import pandas as pd
import os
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


def remove_duplicates_chunks(input_file, output_file, key_cols, chunksize=100_000):
    """
    removes duplicate rows from a large CSV file in chunks by comparing chunks to each other and appending the data to an output file

    hashes key columns to identify duplicates
    """
    seen = set()
    first = True
    for chunk in pd.read_csv(input_file, chunksize=chunksize, low_memory=False):

            # Drop rows missing key fields
            chunk = chunk.dropna(subset=key_cols)

            # Generate tuple keys
            chunk["key"] = chunk[key_cols].apply(lambda r: tuple(r), axis=1)

            # Filter rows not yet seen
            mask = ~chunk["key"].isin(seen)
            new_rows = chunk[mask]

            # Update seen set
            seen.update(new_rows["key"])

            # Drop helper col
            new_rows = new_rows.drop(columns=["key"])

            # Append cleaned rows to output
            new_rows.to_csv(
                output_file,
                mode="w" if first else "a",
                header=first,
                index=False
            )
            first = False

    print("Deduplication complete.")

def divide_by_year(input_file, output_folder):
    """
    Divides a large CSV file into multiple CSV files based on the year in the 'date' column.

    Parameters:
    input_file (str): Path to the input CSV file.
    output_folder (str): Path to the folder where the yearly CSV files will be saved.

    Returns:
    None
    """
    
    chunksize = 100_000
    for chunk in pd.read_csv(input_file, chunksize=chunksize, parse_dates=['date'], low_memory=False):
        chunk['year'] = chunk['date'].dt.year
        for year, group in chunk.groupby('year'):
            output_file = f"{output_folder}/{year}.csv"
            group.to_csv(
                output_file,
                mode='a',
                header=not pd.io.common.file_exists(output_file),
                index=False
            )
    print("Data divided by year complete.")

def get_respondent_names(data_folder="../../data/"):
    """
    Returns a list of respondent names given the original data folder path
    """
    respondents = set()
    folder = f"{data_folder}processed-data/respondents/"
    for year in range(2019, 2026):
       for file in os.listdir(folder + f"{year}/"):
           if file.endswith(".csv"):
                respondents.add(file.replace(".csv", ""))
        
    return list(respondents)

def get_respondent_data(respondent_name, col_names=[], data_folder="../../data/"):
    """
    Returns a concatenated dataframe of a specific respondent from all years
    """
    data_folder = f"{data_folder}processed-data/respondents/"

    final_df = None
    for year in range(2019, 2026):
        if os.path.exists(f"{data_folder}{year}/{respondent_name}.csv") == False:
            continue
        df = pd.read_csv(f"{data_folder}{year}/{respondent_name}.csv", usecols=col_names)
        if final_df is None:
            final_df = df
        else:
            final_df = pd.concat([final_df, df], ignore_index=True)
    
    return final_df

def get_all_data(col_names=[], data_folder="../../data/"):
    """
    Returns a concatenated dataframe of a specific column from all years
    """
    data_folder = f"{data_folder}processed-data/final/"

    final_df = None
    for year in range(2019, 2026):
        df = pd.read_csv(f"{data_folder}{year}_final.csv", usecols=col_names)
        
        if final_df is None:
            final_df = df
        else:
            final_df = pd.concat([final_df, df], ignore_index=True)
    
    return final_df
    
def get_year_data(year, col_names=[], data_folder="../../data/"):
    """
    returns a dataframe of a specific year and columns
    """
    data_folder = f"{data_folder}processed-data/final/"

    if col_names == []:
        # if no columns specified, read all columns
        df = pd.read_csv(f"{data_folder}{year}_final.csv")
    else:
        df = pd.read_csv(f"{data_folder}{year}_final.csv", usecols=col_names)
    
    return df

def get_respondent_year_data(respondent_name, year, col_names=[], data_folder="../../data/"):
    """
    Returns a dataframe of a specific respondent and year
    """
    data_folder = f"{data_folder}processed-data/respondents/"

    df = pd.read_csv(f"{data_folder}{year}/{respondent_name}.csv", usecols=col_names)
    
    return df

def normalize_solar(df):
    # 1. Divide by total daily generation
    # for i in range(24):
    #     df[f'solar_generation_mwh_{i}'] = df[f'solar_generation_mwh_{i}'] / df['total_solar_generation_mwh']

    # 2. Percent-of-peak normalization   
    peak = df[[f'solar_generation_mwh_{i}' for i in range(24)]].max(axis=1)
    for i in range(24):
        df[f'solar_generation_mwh_{i}'] = df[f'solar_generation_mwh_{i}'] / peak

    # 3. Subtract daily mean
    # Z-score within each day
    return df