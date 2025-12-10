from dsan_module.data_cleaning.funcs import remove_missing_and_duplicate_rows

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
    
    # remove missing and duplicate rows
    df = remove_missing_and_duplicate_rows(df)
    
    start = time.time()
    # Convert 'period' to datetime
    df['period'] = pd.to_datetime(df['period'], format="%Y-%m-%dT%H-%M", errors='coerce')
    print(f"{df['period'].isna().sum()} rows with invalid dates dropped")
    df = df.dropna(subset=['period'])  # Drop rows where 'period' is not a datetime
    
    # Separate period into date, hour, and drop period column
    df['date'] = df['period'].dt.date
    df['hour'] = df['period'].dt.hour
    df = df.drop(columns=['period'])

    # select where fuel-type is 'SUN', then drop fuel-type column. also drop type-name column
    df = df[df['fueltype'] == 'SUN']
    df = df.drop(columns=['fueltype', 'type-name'])

    # select where value-units is 'megawatthours', then drop value-units column
    df = df[df['value-units'] == 'megawatthours']
    df = df.drop(columns=['value-units'])



    # Convert 'value' to numeric
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=['value'])  # Drop rows where 'value' is not numeric

    # Pivot to wider format
    # df = df.pivot_table(index=["date", "respondent", "respondent-name", "fueltype", "type-name"], columns='hour', values='value').reset_index()

    # Group by date and respondent-name 
    df = df.sort_values(["date", "respondent-name"])
    # drop respondent column
    df = df.drop(columns=['respondent'])

    #rename respondent-name to respondent
    df = df.rename(columns={"respondent-name": "respondent", "value": "solar_generation_mwh"})

    print("Data transformation took", time.time() - start, "seconds")

    # Save cleaned data
    df.to_csv(output_file, index=False)