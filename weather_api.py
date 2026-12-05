#folosim un api ca sa aflam vremea curenta intr-o anumita zona
import requests
from storage import save_weather_cache, load_weather_cache

"""
linkurile pt documentare
https://open-meteo.com/en/docs - partea cu api documentation
https://open-meteo.com/en/docs/geocoding-api - api response - usage
"""

default = {
    'weather_code': 0,
    'temperature': 20,
    'wind': 0
}

def find_weather(city):
    #luam locatia orasului dorit (ex aici bucuresti)
    url_buc = "https://geocoding-api.open-meteo.com/v1/search"#api ul de la google pt a extrage info despre un anumit oras
    params_buc = {'name':city, 'count': 1, 'language': 'en'}
    r_buc = requests.get(url_buc, params_buc, timeout = 5)

    #print(r_buc.json())

    if r_buc.status_code != 200:
        return f"Failed to get city coordinates"
    
    dict_meteo_buc = r_buc.json()

    if not dict_meteo_buc.get('results'):
        return f"City not found"

    
    lat_buc = dict_meteo_buc['results'][0]['latitude']
    long_buc = dict_meteo_buc['results'][0]['longitude']

    #print(f"{lat_buc} {long_buc}")

    #trimitem locatia prin parametri lat si long catre open-meteo api pt a afla vremea
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat_buc,
        "longitude": long_buc,
        "current": ["weather_code", "temperature_2m", "wind_speed_10m"]
    }

    """
    WMO Weather interpretation codes (WW)
        Code	Description
        0	Clear sky
        1	Mainly clear
        2	Partly cloudy
        3	Overcast
        45	Fog
        48	Depositing rime fog
        51	Light drizzle
        53	Moderate drizzle
        55	Dense drizzle
        56	Light freezing drizzle
        57	Dense freezing drizzle
        61	Slight rain
        63	Moderate rain
        65	Heavy rain
        66	Light freezing rain
        67	Heavy freezing rain
        71	Slight snowfall
        73	Moderate snowfall
        75	Heavy snowfall
        77	Snow grains
        80	Slight rain showers
        81	Moderate rain showers
        82	Violent rain showers
        85	Slight snow showers
        86	Heavy snow showers
        95	Thunderstorm
        96	Thunderstorm with slight hail *
        97	Heavy thunderstorm
        99	Thunderstorm with heavy hail *

    sursa https://open-meteo.com/en/docs sectiunea weather variable documentation

    """

    r = requests.get(url, params, timeout = 5)

    if r.status_code != 200:
        return f"Failed to get city weather"

    dict_meteo = r.json()
    data = {
        'weather_code': dict_meteo['current']['weather_code'],
        'temperature': dict_meteo['current']['temperature_2m'],
        'wind': dict_meteo['current']['wind_speed_10m']
    }
    return data

def get_weather(city):
    data = find_weather(city)
    if type(data) != str:
        save_weather_cache(city, data)
        return data
    else:
        if load_weather_cache(city):
            return load_weather_cache(city)
        else:
            return default

if __name__ == '__main__':
    oras = input("Oras: " )
    print(get_weather(oras))
    
