from dsan_module.data_cleaning.funcs import remove_missing_and_duplicate_rows

import pandas as pd
import time
import os


def clean_daily_weather_data(input_file, output_file, num_rows = None):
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
        print("Only using", num_rows, "rows")
        df = df.head(num_rows)

    # remove missing and duplicate rows
    df = remove_missing_and_duplicate_rows(df)

    # -------------------------------------------------------------

    # Convert date

    # save to output file
    df.to_csv(output_file, index=False)

def clean_hourly_weather_data(input_file, output_file, num_rows = None):
    """
    Processes hourly weather data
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
        print("Only using", num_rows, "rows")
        df = df.head(num_rows)

    # remove missing and duplicate rows
    df = remove_missing_and_duplicate_rows(df)

    # -------------------------------------------------------------

    # Convert date
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['date'])  # Drop rows where 'date' is not a datetime
    
    # Separate period into date, hour, and drop period column
    df['hour'] = df['date'].dt.hour
    df['date'] = df['date'].dt.date

    df = df[['respondent', 'date', 'hour', 'temperature_2m']]

    # select all columns except hour and value as index columns
    index_cols = [c for c in df.columns if c not in ["hour", "value", "temperature_2m"]]
    df = df.pivot_table(index=index_cols, columns='hour', values='temperature_2m').reset_index()

    # save to output file
    df.to_csv(output_file, index=False)
