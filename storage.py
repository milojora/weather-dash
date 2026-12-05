#cache cu date despre un anumit oras in caz ca nu mai e wifi
import os
import json

file = os.path.join("data", "weather_cache.json")

def initializare():
    os.makedirs("data", exist_ok = True) #nu face crize daca folderul exista deja in comparatie cu mkdir
    if not os.path.exists(file):
        with open(file, 'w') as f:
            json.dump({}, f) #file ul este un json valid acum

def formatare(city):
    return city.lower()

def citire_cache():
    initializare()
    #returnez file ul json ca un dictionar
    with open(file, 'r') as  f:
        return json.load(f)

def save_weather_cache(city, data):
    cache = citire_cache()
    cache[formatare(city)] = data
    with open(file, 'w') as f:
        json.dump(cache, f)


def load_weather_cache(city):
    #returneaza ultima intrare in cache pt un oras
    return citire_cache().get(formatare(city))

if __name__ == "__main__":
    print(load_weather_cache("Bucharest"))
    save_weather_cache("Bucharest", {"weather_type": 1})
    print(load_weather_cache("Bucharest"))