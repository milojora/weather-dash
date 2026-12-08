import datetime

import pygame

import ui
from entities import WIDTH, HEIGHT
from game import Game
from stats import show_average_chart
from storage import Score, save_score, top_scores
from weather_api import get_weather_object


# Porneste jocul si leaga ecranele: meniu, oras, joc, game over
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Weather Dash")
    clock = pygame.time.Clock()

    while True:  # bucla meniului, se opreste la "Iesire"
        choice = ui.main_menu(screen, clock)
        if choice == "quit":
            break
        if choice == "scores":
            ui.highscores_screen(screen, clock, top_scores(10))  # cele mai bune 10 scoruri
            continue

        city = ui.city_select(screen, clock)
        if city == "":  # a apasat Esc sau Inapoi
            continue

        # cere vremea o singura data, inainte de joc
        ui.show_message(screen, f"Se incarca vremea pentru {city}...")
        weather = get_weather_object(city)

        action = "again"
        while action == "again":  # "Joaca din nou" foloseste aceeasi vreme
            status, result = Game(screen, clock, weather, city).run()
            if status == "menu":
                break

            # salveaza scorul, cu data de azi
            score = Score(result["score"], city, result["condition"], datetime.date.today().isoformat())
            save_score(score)

            action = ui.game_over_screen(screen, clock, result)
            while action == "stats":
                show_average_chart()  # deschide graficul, jocul asteapta pana il inchizi
                action = ui.game_over_screen(screen, clock, result)

    pygame.quit()


# main() porneste doar cand rulezi direct "python main.py"
if __name__ == "__main__":
    main()
