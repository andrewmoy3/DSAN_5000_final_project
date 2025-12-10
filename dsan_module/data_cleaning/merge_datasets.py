import pandas as pd
import time
import os


def merge(file_one, file_two, output_file, on_cols):
    """
    Joins cleaned solar generation data with cleaned weather data.
    Joins on 'date' and 'respondent-name'
    Saves the joined data to the provided output file.

    Parameters:
    - solar_file: path to the cleaned solar generation CSV file
    - weather_file: path to the cleaned weather CSV file
    - output_file: path to save the joined CSV file
    """
    
    solar_df = pd.read_csv(file_one)
    weather_df = pd.read_csv(file_two)

    # Inner join on hour, date and respondent-name
    merged_df = pd.merge(solar_df, weather_df, left_on=on_cols, right_on=on_cols, how='inner')

    # Save joined data
    merged_df.to_csv(output_file, index=False)