from dsan_module.data_cleaning.funcs import remove_missing_and_duplicate_rows, remove_duplicates_chunks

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
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    print(f"Number of missing dates: {df['date'].isna().sum()}")
    df = df.dropna(subset=['date'])  
    df['date'] = df['date'].dt.date


    # save to output file
    df.to_csv(output_file, index=False)

def clean_hourly_weather_data(input_file, output_file):
    """
    Processes hourly weather data
    Remove duplicate rows, 
    Saves the cleaned data to the provided output file.

    Parameters:
    - input_file: path to the raw CSV file
    - output_file: path to save the cleaned CSV file
    - num_rows: number of rows to read from the input file (for testing purposes) -- if not provided, read all rows
    """
    temp_file = "temp.csv"

    chunksize = 100_000
    first = True
    for chunk in pd.read_csv(input_file, chunksize=chunksize):
        df = chunk
        print(len(df))
        
        # remove missing and duplicate rows
        df = remove_missing_and_duplicate_rows(df)

        # -------------------------------------------------------------

        # Convert date
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df = df.dropna(subset=['date'])  # Drop rows where 'date' is not a datetime
        
        # Separate period into date, hour, and drop period column
        df['hour'] = df['date'].dt.hour
        df['date'] = df['date'].dt.date

        # save to output file
        df.to_csv(
            temp_file,
            mode='w' if first else 'a',   
            index=False,
            header=first                 
        )

        first = False

    remove_duplicates_chunks(temp_file, output_file, key_cols=['date', 'hour', 'respondent'], chunksize=chunksize)
    # remove temporary file
    os.remove(temp_file)