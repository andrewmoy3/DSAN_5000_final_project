import pandas as pd
import time
import os

def clean_solar_generation_data(input_file, output_file, num_rows = None):
    """
    Remove duplicate rows, 
    Saves the cleaned data to the provided output file.

    Parameters:
    - input_file: path to the raw CSV file
    - output_file: path to save the cleaned CSV file
    - num_rows: number of rows to read from the input file (for testing purposes) -- if not provided, read all rows
    """
    df = pd.read_csv(input_file)
    
    # if num_rows exists, only use that many rows
    if num_rows:
        print("Only using", num_rows)
        df = df.tail(num_rows)
    
    start = time.time()

    # Remove duplicates
    print(len(df), "rows before removing duplicates")
    df = df.drop_duplicates()
    print(len(df), "rows after removing duplicates")

    # Remove rows with missing values
    print(len(df), "rows before removing missing values")
    df = df.dropna()
    print(len(df), "rows after removing missing values")

    print("Removing duplicates and missing values took", time.time() - start, "seconds")

    start = time.time()
    # Convert 'period' to datetime
    df['period'] = pd.to_datetime(df['period'], errors='coerce')
    df = df.dropna(subset=['period'])  # Drop rows where 'period' is not a datetime
    
    # Separate period into date, hour
    df['date'] = df['period'].dt.date
    df['hour'] = df['period'].dt.hour

    # Convert 'value' to numeric
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=['value'])  # Drop rows where 'value' is not numeric

    # Pivot to wider format
    df = df.pivot_table(index=["date", "respondent", "respondent-name", "fueltype", "type-name"], columns='hour', values='value').reset_index()

    print("Data transformation took", time.time() - start, "seconds")

    # Save cleaned data
    df.to_csv(output_file, index=False)

clean_solar_generation_data("../../data/raw-data/solar_generation.csv", "../../data/processed-data/solar_generation.csv")