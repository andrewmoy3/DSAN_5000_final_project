import openmeteo_requests
from map_datasets import respondent_map

import pandas as pd
import os
import time
import requests_cache
from retry_requests import retry

# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after = -1)
retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2)
openmeteo = openmeteo_requests.Client(session = retry_session)

def fetch(lat, lon, start_date, end_date):
    """
    Fetches weather data from the Open-Meteo API for given parameters.
    """
    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "daily": ["sunrise", "sunset", "temperature_2m_max", "temperature_2m_mean", "temperature_2m_min", "wind_speed_10m_max", "wind_gusts_10m_max", "cloud_cover_min", "cloud_cover_mean", "cloud_cover_max", "relative_humidity_2m_mean", "relative_humidity_2m_min", "relative_humidity_2m_max", "wind_gusts_10m_mean", "wind_speed_10m_mean", "wind_gusts_10m_min", "wind_speed_10m_min"],
        "hourly": ["temperature_2m", "relative_humidity_2m", "dew_point_2m", "precipitation", "wind_direction_10m", "wind_speed_100m", "wind_speed_10m", "wind_direction_100m", "pressure_msl", "surface_pressure", "cloud_cover", "cloud_cover_mid", "cloud_cover_high", "cloud_cover_low", "direct_normal_irradiance", "diffuse_radiation", "direct_radiation", "shortwave_radiation"],
        "timezone": "auto",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
    }
    responses = openmeteo.weather_api(url, params=params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]
    print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
    print(f"Elevation: {response.Elevation()} m asl")
    print(f"Timezone: {response.Timezone()}{response.TimezoneAbbreviation()}")
    print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

    # Process hourly data. The order of variables needs to be the same as requested.
    hourly = response.Hourly()
    hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy()
    hourly_relative_humidity_2m = hourly.Variables(1).ValuesAsNumpy()
    hourly_dew_point_2m = hourly.Variables(2).ValuesAsNumpy()
    hourly_precipitation = hourly.Variables(3).ValuesAsNumpy()
    hourly_wind_direction_10m = hourly.Variables(4).ValuesAsNumpy()
    hourly_wind_speed_100m = hourly.Variables(5).ValuesAsNumpy()
    hourly_wind_speed_10m = hourly.Variables(6).ValuesAsNumpy()
    hourly_wind_direction_100m = hourly.Variables(7).ValuesAsNumpy()
    hourly_pressure_msl = hourly.Variables(8).ValuesAsNumpy()
    hourly_surface_pressure = hourly.Variables(9).ValuesAsNumpy()
    hourly_cloud_cover = hourly.Variables(10).ValuesAsNumpy()
    hourly_cloud_cover_mid = hourly.Variables(11).ValuesAsNumpy()
    hourly_cloud_cover_high = hourly.Variables(12).ValuesAsNumpy()
    hourly_cloud_cover_low = hourly.Variables(13).ValuesAsNumpy()
    hourly_direct_normal_irradiance = hourly.Variables(14).ValuesAsNumpy()
    hourly_diffuse_radiation = hourly.Variables(15).ValuesAsNumpy()
    hourly_direct_radiation = hourly.Variables(16).ValuesAsNumpy()
    hourly_shortwave_radiation = hourly.Variables(17).ValuesAsNumpy()

    hourly_data = {"date": pd.date_range(
        start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
        end =  pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
        freq = pd.Timedelta(seconds = hourly.Interval()),
        inclusive = "left"
    )}

    hourly_data["temperature_2m"] = hourly_temperature_2m
    hourly_data["relative_humidity_2m"] = hourly_relative_humidity_2m
    hourly_data["dew_point_2m"] = hourly_dew_point_2m
    hourly_data["precipitation"] = hourly_precipitation
    hourly_data["wind_direction_10m"] = hourly_wind_direction_10m
    hourly_data["wind_speed_100m"] = hourly_wind_speed_100m
    hourly_data["wind_speed_10m"] = hourly_wind_speed_10m
    hourly_data["wind_direction_100m"] = hourly_wind_direction_100m
    hourly_data["pressure_msl"] = hourly_pressure_msl
    hourly_data["surface_pressure"] = hourly_surface_pressure
    hourly_data["cloud_cover"] = hourly_cloud_cover
    hourly_data["cloud_cover_mid"] = hourly_cloud_cover_mid
    hourly_data["cloud_cover_high"] = hourly_cloud_cover_high
    hourly_data["cloud_cover_low"] = hourly_cloud_cover_low
    hourly_data["direct_normal_irradiance"] = hourly_direct_normal_irradiance
    hourly_data["diffuse_radiation"] = hourly_diffuse_radiation
    hourly_data["direct_radiation"] = hourly_direct_radiation
    hourly_data["shortwave_radiation"] = hourly_shortwave_radiation


    # Process daily data. The order of variables needs to be the same as requested.
    daily = response.Daily()
    daily_sunrise = daily.Variables(0).ValuesInt64AsNumpy()
    daily_sunset = daily.Variables(1).ValuesInt64AsNumpy()
    daily_temperature_2m_max = daily.Variables(2).ValuesAsNumpy()
    daily_temperature_2m_mean = daily.Variables(3).ValuesAsNumpy()
    daily_temperature_2m_min = daily.Variables(4).ValuesAsNumpy()
    daily_wind_speed_10m_max = daily.Variables(5).ValuesAsNumpy()
    daily_wind_gusts_10m_max = daily.Variables(6).ValuesAsNumpy()
    daily_cloud_cover_min = daily.Variables(7).ValuesAsNumpy()
    daily_cloud_cover_mean = daily.Variables(8).ValuesAsNumpy()
    daily_cloud_cover_max = daily.Variables(9).ValuesAsNumpy()
    daily_relative_humidity_2m_mean = daily.Variables(10).ValuesAsNumpy()
    daily_relative_humidity_2m_min = daily.Variables(11).ValuesAsNumpy()
    daily_relative_humidity_2m_max = daily.Variables(12).ValuesAsNumpy()
    daily_wind_gusts_10m_mean = daily.Variables(13).ValuesAsNumpy()
    daily_wind_speed_10m_mean = daily.Variables(14).ValuesAsNumpy()
    daily_wind_gusts_10m_min = daily.Variables(15).ValuesAsNumpy()
    daily_wind_speed_10m_min = daily.Variables(16).ValuesAsNumpy()

    daily_data = {"date": pd.date_range(
        start = pd.to_datetime(daily.Time(), unit = "s", utc = True),
        end =  pd.to_datetime(daily.TimeEnd(), unit = "s", utc = True),
        freq = pd.Timedelta(seconds = daily.Interval()),
        inclusive = "left"
    )}

    daily_data["sunrise"] = daily_sunrise
    daily_data["sunset"] = daily_sunset
    daily_data["temperature_2m_max"] = daily_temperature_2m_max
    daily_data["temperature_2m_mean"] = daily_temperature_2m_mean
    daily_data["temperature_2m_min"] = daily_temperature_2m_min
    daily_data["wind_speed_10m_max"] = daily_wind_speed_10m_max
    daily_data["wind_gusts_10m_max"] = daily_wind_gusts_10m_max
    daily_data["cloud_cover_min"] = daily_cloud_cover_min
    daily_data["cloud_cover_mean"] = daily_cloud_cover_mean
    daily_data["cloud_cover_max"] = daily_cloud_cover_max
    daily_data["relative_humidity_2m_mean"] = daily_relative_humidity_2m_mean
    daily_data["relative_humidity_2m_min"] = daily_relative_humidity_2m_min
    daily_data["relative_humidity_2m_max"] = daily_relative_humidity_2m_max
    daily_data["wind_gusts_10m_mean"] = daily_wind_gusts_10m_mean
    daily_data["wind_speed_10m_mean"] = daily_wind_speed_10m_mean
    daily_data["wind_gusts_10m_min"] = daily_wind_gusts_10m_min
    daily_data["wind_speed_10m_min"] = daily_wind_speed_10m_min

    daily_df = pd.DataFrame(data = daily_data)
    hourly_df = pd.DataFrame(data = hourly_data)
    return daily_df, hourly_df

def fetch_weather_data():
    """
    Loops through respondent maps and fetches hourly and daily weather data for each location.
    Iteratively appends/saves daily and hourly data to separate CSV files.
    """
    # reset output files
    if os.path.exists("../../data/raw-data/daily_weather_data.csv"):
        os.remove("../../data/raw-data/daily_weather_data.csv")
    if os.path.exists("../../data/raw-data/hourly_weather_data.csv"):
        os.remove("../../data/raw-data/hourly_weather_data.csv")
        
    for respondent, (lat, lon) in respondent_map.items():
        print(f"Fetching data for {respondent} at ({lat}, {lon})")
        start_date = "2019-01-01"
        end_date = "2025-12-04"
        daily_df, hourly_df = fetch(lat, lon, start_date, end_date)
        print(len(daily_df), "daily rows and", len(hourly_df), "hourly rows fetched")
        daily_df["respondent"] = respondent
        hourly_df["respondent"] = respondent
        daily_df.to_csv("../../data/raw-data/daily_weather_data.csv", mode="a", index=False, header=not os.path.exists("../../data/raw-data/daily_weather_data.csv"))
        hourly_df.to_csv("../../data/raw-data/hourly_weather_data.csv", mode="a", index=False, header=not os.path.exists("../../data/raw-data/hourly_weather_data.csv"))
        time.sleep(60)

fetch_weather_data()