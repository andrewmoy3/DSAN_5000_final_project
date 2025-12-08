import pandas as pd


def clean_merged_data(merged_data_file, respondent_folder_path):
    df = pd.read_csv(merged_data_file)
    respondents = df['respondent'].unique()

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

    # rename columns
    df.columns = [f"{feat}_{hour}" if hour != '' else feat for feat, hour in df.columns]

    # Separate dfs into respondent files
    for respondent in respondents:
        r_df = df[df['respondent'] == respondent]
        r_df.to_csv(f"{respondent_folder_path}/{respondent}.csv", index=False)

