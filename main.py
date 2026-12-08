import datetime

import pygame

import Ui
from entities import WIDTH, HEIGHT
from game import Game
from stats import show_average_chart
from storage import Score, save_score, top_scores
from weather_api import get_weather_object
from weather_effects import ClearWeather


def load_weather(city):
    """Descarca vremea orasului; daca nu merge (fara internet), intoarce vreme senina."""
    # Se apeleaza o singura data, inainte de joc: face cereri pe internet si ar ingheta fereastra.
    try:
        return get_weather_object(city)
    except Exception as error:  # fara internet, timeout etc.
        print("Eroare la vreme, folosesc vreme senina:", error)
        return ClearWeather(20, 0)  # (temperatura, vant)


def save_result(result):
    """Salveaza scorul unei partide in data/scores.json (prin storage.py)."""
    score = Score(
        result["score"],
        result["city"],
        result["condition"],  # mereu weather.condition, ca graficele sa recunoasca numele
        datetime.date.today().isoformat(),
    )
    save_score(score)


def open_stats():
    """Deschide graficul cu scorul mediu pe tip de vreme (jocul asteapta pana il inchizi)."""
    try:
        show_average_chart()
    except Exception as error:
        print("Nu pot afisa graficul:", error)


def main():
    """Porneste pygame si leaga ecranele: meniu, oras, joc, game over."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Weather Dash")
    clock = pygame.time.Clock()

    # Bucla meniului: ruleaza pana cand jucatorul alege "Iesire".
    while True:
        choice = Ui.main_menu(screen, clock)
        if choice == "quit":
            break
        if choice == "scores":
            Ui.highscores_screen(screen, clock, top_scores(10))
            continue

        # "Joaca": alegem orasul, apoi descarcam vremea.
        city = Ui.city_select(screen, clock)
        if not city:  # Esc sau Inapoi
            continue
        Ui.show_message(screen, f"Se incarca vremea pentru {city}...")
        weather = load_weather(city)

        # Bucla partidelor: "Joaca din nou" refoloseste aceeasi vreme, fara alta cerere.
        while True:
            status, result = Game(screen, clock, weather, city).run()
            if status == "qUit":
                pygame.qUit()
                return
            if status == "menu":
                break
            save_result(result)
            action = Ui.game_over_screen(screen, clock, result)
            while action == "stats":  # dupa grafic revenim la game over
                open_stats()
                action = Ui.game_over_screen(screen, clock, result)
            if action != "again":
                break

    pygame.quit()


if __name__ == "__main__":
    main()
