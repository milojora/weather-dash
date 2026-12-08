#clasele pt fiecare tip de vreme
def code_to_condition(code):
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
    if code in (0, 1, 2, 3):
        return "senin"
    elif code in (45, 48):
        return "ceata"
    elif code in (51,  53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "ploaie"
    elif code in (71, 73, 75, 77, 85, 86):
        return "ninsoare"
    elif code in (95, 96, 97, 99):
        return "furtuna"
    return "senin"

class Weather():
    def __init__(self, temperature, wind):
        self.temperature = temperature
        self.condition = "senin"
        self.wind = wind
        self.multiplicare_fall_speed = 1.0
        self.alunecare = 1.0
        self.multiplicare_spawn_rate = 1.0 #cad mai multe obiecte
        self.drift = wind*0.1
        self.hazard_chance = 0.3 #30% din obiecte sunt hazarduri
        self.visibility = 1.0 #100% vizibilitate
        if temperature > 20:
            self.multiplicare_spawn_rate = 1.2
        if temperature < 0:
            self.multiplicare_spawn_rate =  0.8


    
    def background(self, screen):
        screen.fill((135, 206, 235)) #valori rgb pt sky blue
    
    def apply_to_game(self, game):
        pass
    
    def __str__(self):
        return f"{self.condition}, {self.temperature}°C, vant {self.wind}"

class ClearWeather(Weather):
    pass

class RainWeather(Weather):
    def __init__(self, temperature, wind):
        super().__init__(temperature, wind)
        self.condition = "ploaie"
        self.multiplicare_fall_speed = 1.5
        self.drift *= 1.2
    
    def background(self, screen):
        screen.fill((165, 165, 165)) #valori pt rain grey
    
class SnowWeather(Weather):
    def __init__(self, temperature, wind):
        super().__init__(temperature, wind)
        self.condition = "ninsoare"
        self.alunecare = 0.3
    
    def background(self, screen):
        screen.fill((243, 246, 251))#snow white

class StormWeather(Weather):
    def __init__(self, temperature, wind):
        super().__init__(temperature, wind)
        self.condition = "furtuna"
        self.multiplicare_fall_speed = 1.8
        self.multiplicare_spawn_rate *= 1.3
        self.hazard_chance = 0.6
        self.drift *= 1.5
    
    def background(self, screen):
        screen.fill((116, 120, 128))#storm grey

class FogWeather(Weather):
    def __init__(self, temperature, wind):
        super().__init__(temperature, wind)
        self.condition = "ceata"
        self.visibility = 0.5  #vezi doar 50% din ecran
        self.multiplicare_fall_speed = 0.9
    
    def background(self, screen):
        screen.fill((201, 200, 199))#fog grey


def create_weather(data):
    condition = code_to_condition(data['weather_code'])
    if condition == "ploaie":
        return RainWeather(data['temperature'], data['wind'])
    elif condition == "ninsoare":
        return SnowWeather(data['temperature'], data['wind'])
    elif condition == "furtuna":
        return StormWeather(data['temperature'], data['wind'])
    elif condition == "ceata":
        return FogWeather(data['temperature'], data['wind'])
    return ClearWeather(data['temperature'], data['wind'])

def get_forced_weather(condition, temp = 15, wind = 10):#pt demo
    if condition == "ploaie":
        return RainWeather(temp, wind)
    elif condition == "ninsoare":
        return SnowWeather(temp, wind)
    elif condition == "furtuna":
        return StormWeather(temp, wind)
    elif condition == "ceata":
        return FogWeather(temp, wind)
    return ClearWeather(temp, wind)


if __name__ == "__main__":
    for name in ("senin", "ploaie", "ninsoare", "furtuna", "ceata"):
        w = get_forced_weather(name)
        print(w.condition, type(w).__name__, w.multiplicare_fall_speed)