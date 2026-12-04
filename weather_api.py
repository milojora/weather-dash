#folosim un api ca sa aflam vremea curenta intr-o anumita zona
import requests
import json


"""
linkurile pt documentare
https://open-meteo.com/en/docs - partea cu api documentation
https://open-meteo.com/en/docs/geocoding-api - api response - usage
"""

def get_weather(city):
    #luam locatia orasului dorit (ex aici bucuresti)
    url_buc = "https://geocoding-api.open-meteo.com/v1/search"#api ul de la google pt a extrage info despre un anumit oras
    params_buc = {'name':city, 'count': 1, 'language': 'en'}
    r_buc = requests.get(url_buc, params_buc)

    #print(r_buc.json())

    dict_buc = r_buc.json()
    lat_buc = dict_buc['results'][0]['latitude']
    long_buc = dict_buc['results'][0]['longitude']

    #print(f"{lat_buc} {long_buc}")

    #trimitem locatia prin parametri lat si long catre open-meteo api pt a afla vremea
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat_buc,
        "longitude": long_buc,
        "current": "weather_code",
    }

    """
    wmo (World Meteorological Organization) codes

    00	Cloud development not observed / clear sky
    01	Clouds generally dissolving or becoming less developed
    02	State of sky on the whole unchanged
    03	Clouds generally forming or developing
    04	Visibility reduced by smoke or volcanic ash
    05	Haze
    10	Mist
    20–24	Recent drizzle, rain, snow, mixed precipitation, or freezing rain (not as showers)
    25–27	Recent showers of rain, snow, or hail
    28	Fog or ice fog
    29	Thunderstorm (with or without precipitation)
    61, 63, 65	Slight, moderate, or heavy rain
    66, 67	Light or moderate/heavy freezing rain
    71, 73, 75	Slight, moderate, or heavy snow
    80–82	Rain showers (slight, moderate, or violent)
    85, 86	Snow showers (slight or heavy)
    95	Thunderstorm (slight or moderate)
    96, 99	Thunderstorm with slight or heavy hail

    sursa https://www.nodc.noaa.gov/archive/arc0021/0002199/1.1/data/0-data/HTML/WMO-CODE/WMO4677.HTM

    """

    r = requests.get(url, params)
    dict = r.json()
    print(dict['current']['weather_code'])



get_weather('Bucharest')