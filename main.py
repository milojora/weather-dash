
import json
import os
from datetime import date

import pygame

import ui
from entities import WIDTH, HEIGHT
from game import Game

try:
    from weather_api import get_weather_object
except Exception as error:  
    print("Nu pot importa weather_api:", error)
    get_weather_object = None

SCORES_FILE = os.path.join("data", "scores.json")


class FakeWeather:
    """Vreme de rezerva, daca API-ul nu merge."""

    condition = "clear"
    temperature = 20
    wind_speed = 5
    effect = None


def load_weather(city):
    if get_weather_object:
        try:
            return get_weather_object(city)
        except Exception as error:  # fara internet, timeout etc.
            print("Eroare la vreme:", error)
    return FakeWeather()


def load_scores():
    try:
        with open(SCORES_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def save_score(result):
    scores = load_scores()
    scores.append({
        "score": result["score"],
        "city": result["city"],
        "weather": result["condition"],
        "date": date.today().isoformat(),
    })
    os.makedirs("data", exist_ok=True)
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, indent=2)


def open_stats():
    """Deschide graficele din stats.py """
    try:
        import stats
    except Exception as error:
        print("Nu pot deschide stats.py:", error)
        return
    for name in ("show_charts", "show_stats", "plot_all", "main"):
        if hasattr(stats, name):
            getattr(stats, name)()
            return
    print("stats.py nu are nicio functie care sa deschida graficele.")


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Weather Dash")
    clock = pygame.time.Clock()

    while True:
        choice = ui.main_menu(screen, clock)
        if choice == "quit":
            break
        if choice == "scores":
            ui.highscores_screen(screen, clock, load_scores())
            continue

        city = ui.city_select(screen, clock)
        if not city:
            continue
        ui.show_message(screen, f"Loading weather for {city}...")
        weather = load_weather(city)

        while True:
            status, result = Game(screen, clock, weather, city).run()
            if status == "quit":
                pygame.quit()
                return
            if status == "menu":
                break
            save_score(result)
            action = ui.game_over_screen(screen, clock, result)
            while action == "stats":
                open_stats()
                action = ui.game_over_screen(screen, clock, result)
            if action != "again":
                break

    pygame.quit()


if __name__ == "__main__":
    main()
