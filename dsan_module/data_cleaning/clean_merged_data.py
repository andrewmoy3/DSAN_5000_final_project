import pandas as pd
import os


def clean_merged_data(merged_data_file, daily_weather_file, respondent_folder_path, final_df_file):

    df = pd.read_csv(merged_data_file)

    print("Merged data shape:", df.shape)

    # Convert 'date' to datetime
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['date'])  # Drop rows where 'date' is not a datetime

    # Convert all dates into a single row per date and respondent
    features = [col for col in df.columns if col not in ['date', 'respondent', 'hour']]
    
    # Delete rows if 24 hours are not present for that date and respondent
    df = df.groupby(["date", "respondent"]).filter(lambda g: set(g["hour"]) == set(range(24)))

    # Pivot to wider format, each feature gets 24 columns
    df = df.pivot_table(index=['date', 'respondent'], columns='hour', values=features).reset_index()
    print("Data shape after pivoting to wide format:", df.shape)

    # rename columns
    df.columns = [f"{feat}_{hour}" if hour != '' else feat for feat, hour in df.columns]
    
    # Merge daily weather data on date and respondent
    daily_weather_df = pd.read_csv(daily_weather_file)
    daily_weather_df['date'] = pd.to_datetime(daily_weather_df['date'], errors='coerce')
    daily_weather_df = daily_weather_df.dropna(subset=['date'])  

    final_df = pd.merge(df, daily_weather_df, on=['date', 'respondent'], how='inner')

    # Create total solar generated per day
    final_df['total_solar_generation_mwh'] = final_df[[col for col in final_df.columns if col.startswith('solar_generation_mwh_')]].sum(axis=1)
    
    # Some sums are always zero. Group by respondent, if total is always zero, remove all of that respondent
    respondents_to_remove = final_df.groupby('respondent')['total_solar_generation_mwh'].sum()
    respondents_to_remove = respondents_to_remove[respondents_to_remove == 0].index
    final_df = final_df[~final_df['respondent'].isin(respondents_to_remove)]

    print("Final data shape after merging daily weather data:", final_df.shape)
    final_df.to_csv(f"{final_df_file}", index=False)

    # Separate dfs into respondent files
    for respondent in final_df['respondent'].unique():
        if not os.path.exists(respondent_folder_path+f"/{respondent}"):
            os.makedirs(respondent_folder_path +f"/{respondent}")
        r_df = final_df[final_df['respondent'] == respondent]
        r_df.to_csv(f"{respondent_folder_path}/{respondent}.csv", index=False)



