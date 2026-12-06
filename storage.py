#cache cu date despre un anumit oras retine istoric + istoric scoruri
import os
import json
import numpy as np

file = os.path.join("data", "weather_cache.json")
file_score = os.path.join("data", "scores.json")

def initializare():
    os.makedirs("data", exist_ok = True) #nu face crize daca folderul exista deja in comparatie cu mkdir
    if not os.path.exists(file):
        with open(file, 'w') as f:
            json.dump({}, f) #file ul este un json valid acum

def initializare_scor():
    os.makedirs("data", exist_ok = True)
    if not os.path.exists(file_score):
        with open(file_score, 'w') as f_score:
            json.dump([], f_score)#lista goala ca sa am un json valid

def formatare(city):
    return city.strip().lower()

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


class Score():
    def __init__(self, points, city, condition, date):
        self.points = points
        self.city = city
        self.condition = condition
        self.date = date

    def score_to_dict(self):#transform obiectul in dictionar pt ca json nu poate stoca obiecte
        return {
            "points": self.points,
            "city": self.city,
            "date": self.date,
            "condition": self.condition
        }

    def __lt__(self, other):
        return self.points < other.points

    def __str__(self):
        return f"{self.points} pts - {self.city} ({self.condition})"

def score_from_dict(data):
    return Score(data['points'], data['city'], data['condition'], data['date'])

def load_score():
    initializare_scor()
    with open(file_score, 'r') as  f_score:
        return [score_from_dict(x) for x in json.load(f_score)]

def save_score(score):
    scores = load_score()
    scores.append(score)
    with open(file_score, 'w') as f_score:
        json.dump([x.score_to_dict() for x in scores], f_score)

def top_scores(n):
    scores = load_score()
    return sorted(scores, key=lambda x: x.points, reverse=True)[:n]#top n scoruri

if __name__ == "__main__":
    if not load_score():
        teste = [
            Score(80,  "Bucharest", "senin",    "2026-12-01"),
            Score(95,  "Tokyo",     "senin",    "2026-12-01"),
            Score(120, "Bucharest", "senin",    "2026-12-02"),
            Score(70,  "Cluj",      "ploaie",   "2026-12-02"),
            Score(110, "Paris",     "ploaie",   "2026-12-03"),
            Score(90,  "Bucharest", "ploaie",   "2026-12-03"),
            Score(60,  "Oslo",      "ninsoare", "2026-12-04"),
            Score(85,  "Reykjavik", "ninsoare", "2026-12-04"),
            Score(130, "Buzau",     "ceata",    "2026-12-05"),
            Score(100, "London",    "ceata",    "2026-12-05"),
            Score(150, "Dubai",     "senin",    "2026-12-06"),
            Score(45,  "Miami",     "furtuna",  "2026-12-06"),
            Score(65,  "Bucharest", "furtuna",  "2026-12-07"),
            Score(140, "Tokyo",     "senin",    "2026-12-07"),
            Score(105, "Oslo",      "ninsoare", "2026-12-08"),
        ]
        for s in teste:
            save_score(s)

    for s in top_scores(5):
        print(s)