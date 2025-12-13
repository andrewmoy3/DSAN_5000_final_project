import os
import requests
import pandas as pd

def fetch_solar_generation_data(output_file):
    """
    Fetches solar generation and solar battery use data from the EIA API in chunks of 5000 records, and saves the data as CSV files in the data folder.
    The data is from 2019-01-01 to 2025-12-04 and is hourly.
    """
    def fetch_data(offset):
        url = f"https://api.eia.gov/v2/electricity/rto/fuel-type-data/data/?frequency=local-hourly&data[0]=value&facets[fueltype][]=SNB&facets[fueltype][]=SNB&facets[fueltype][]=SUN&start=2019-01-01T00-05:00&end=2025-12-05T00-05:00&sort[0][column]=period&sort[0][direction]=asc&offset=0&length=5000&api_key={API_KEY}&offset={offset}"
        response = requests.get(url)
        try:
            data = response.json()
        except ValueError:
            print("Response:", response.content)
            return None
        return data
        
    API_KEY = os.environ.get("EIA_API_KEY")

    offset = 0

    # fetch once to get first 5000, and loop if there are more than 5000
    response = fetch_data(offset)
    print(response['response']['total'])
    num_records = int(response['response']['total'])
    data = response['response']['data']

    # write to output file
    with open(f"{output_file}", "w") as f:
        df = pd.DataFrame(data)
        df.to_csv(f, index=False)

    for offset in range(5000, num_records, 5000):
        print(offset, num_records)
        data = fetch_data(offset)['response']['data']
        with open(f"{output_file}", "a") as f:
            df = pd.DataFrame(data)
            df.to_csv(f, index=False)