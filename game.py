import math
import random

import pygame

from entities import WIDTH, HEIGHT, Player, Coin, Star, Hazard
from Ui import draw_text, quit_app
from weather_effects import ClearWeather, RainWeather, SnowWeather, StormWeather, FogWeather

# Tastele 1-5 schimba vremea in timpul joculUi (mod demo)
DEMO_KEYS = {
    pygame.K_1: ClearWeather,
    pygame.K_2: RainWeather,
    pygame.K_3: SnowWeather,
    pygame.K_4: StormWeather,
    pygame.K_5: FogWeather,
}


# Alege ce cade urmatorul: piatra, stea sau moneda
def new_object(hazard_chance):
    roll = random.randrange(100)  # numar intre 0 si 99
    if roll < hazard_chance * 100:  # hazard_chance 0.3 = 30% sanse de piatra
        return Hazard()
    if roll > 92:  # aproximativ 7% sunt stele
        return Star()
    return Coin()


# O partida de joc
class Game:
    # Pregateste jucatorul, scorul, vietile si vremea
    def __init__(self, screen, clock, weather, city):
        self.screen = screen
        self.clock = clock
        self.city = city
        self.real_weather = weather  # vremea reala a orasului
        self.wind_dir = random.choice([-1, 1])  # vantul bate spre stanga sau spre dreapta
        self.player = Player()
        self.objects = []  # obiectele care cad acum
        self.score = 0
        self.lives = 3
        self.timer = 0  # cadre trecute de la ultimul obiect aparut
        self.flash = 0  # cadre ramase din fulger
        self.demo = False

        # voalul de ceata si ecranul alb pentru fulger (semi-transparente)
        self.fog = pygame.Surface((WIDTH, HEIGHT))
        self.fog.fill((190, 195, 200))
        self.fog.set_alpha(150)
        self.white = pygame.Surface((WIDTH, HEIGHT))
        self.white.fill((255, 255, 255))
        self.white.set_alpha(150)

        self.set_weather(weather)

    # Seteaza vremea curenta, directia vantului si particulele (picaturi sau fulgi)
    def set_weather(self, weather):
        self.weather = weather
        # directia vantulUi + limita de 3 pixeli pe cadru
        self.drift = self.wind_dir * weather.drift
        if self.drift > 3:
            self.drift = 3
        if self.drift < -3:
            self.drift = -3

        # numarul de particule: 130 la ploaie si furtuna, 110 la ninsoare, 0 in rest
        count = 0
        if weather.condition == "ploaie" or weather.condition == "furtuna":
            count = 130
        if weather.condition == "ninsoare":
            count = 110
        self.particles = [[random.randrange(WIDTH), random.randrange(HEIGHT)] for i in range(count)]

    # Citeste tastele apasate; intoarce "menu" daca s-a apasat Esc
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key in DEMO_KEYS:
                    self.demo = True
                    weather_class = DEMO_KEYS[event.key]
                    # pastram temperatura si vantul reale, schimbam doar tipul vremii
                    self.set_weather(weather_class(self.real_weather.temperature, self.real_weather.wind))
        return ""

    # Un pas de joc: jucator, obiecte noi, miscare, coliziuni, particule, fulger
    def update(self):
        self.player.update(pygame.key.get_pressed(), self.weather.alunecare)

        # intervalul dintre doua obiecte noi, in cadre (minim 15)
        interval = 50 / self.weather.multiplicare_spawn_rate - self.score // 100
        if interval < 15:
            interval = 15
        self.timer += 1
        if self.timer >= interval:
            self.timer = 0
            self.objects.append(new_object(self.weather.hazard_chance))

        for obj in self.objects:
            obj.update(self.weather.multiplicare_fall_speed, self.drift)

        # lista cu dreptunghiul fiecarui obiect, apoi pozitiile celor atinse de jucator
        rects = list(map(lambda o: o.get_rect(), self.objects))
        caught = []
        for i in self.player.get_rect().collidelistall(rects):
            obj = self.objects[i]
            if obj.is_hazard:
                self.lives -= 1
            else:
                self.score += obj.value
            caught.append(obj)

        # raman doar obiectele neprinse care nu au iesit din ecran
        self.objects = list(filter(lambda o: o not in caught and o.y < HEIGHT, self.objects))

        # muta picaturile sau fulgii
        for p in self.particles:
            if self.weather.condition == "ninsoare":
                p[1] += 2
                p[0] += math.sin(p[1] / 30) + self.drift  # fulgii se leagana
            else:
                p[1] += 12
                p[0] += self.drift * 2
            if p[1] > HEIGHT:
                p[1] = 0  # reapare sus
            p[0] = p[0] % WIDTH  # iese pe o parte, intra pe cealalta

        # pe furtuna apare din cand in cand un fulger de 6 cadre
        if self.weather.condition == "furtuna" and random.randrange(150) == 0:
            self.flash = 6

    # Deseneaza un cadru: fundal, particule, obiecte, jucator, ceata, fulger si textele
    def draw(self):
        cond = self.weather.condition
        self.weather.background(self.screen)  # coloreaza fundalul dupa vreme
        if cond == "senin":
            pygame.draw.circle(self.screen, (255, 230, 90), (WIDTH - 100, 90), 45)  # soarele

        for p in self.particles:
            if cond == "ninsoare":
                pygame.draw.circle(self.screen, (255, 255, 255), (int(p[0]), int(p[1])), 3)
            else:
                pygame.draw.line(self.screen, (180, 200, 235), (p[0], p[1]), (p[0] + self.drift * 3, p[1] + 12), 2)

        # visibility 1.0 = se vad toate obiectele, 0.5 = doar cele din jumatatea de jos
        visible = list(filter(lambda o: o.y > HEIGHT * (1 - self.weather.visibility), self.objects))
        for obj in visible:
            obj.draw(self.screen)
        self.player.draw(self.screen)

        if cond == "ceata":
            self.screen.blit(self.fog, (0, 0))
        if self.flash > 0:
            self.screen.blit(self.white, (0, 0))
            self.flash -= 1

        color = (20, 20, 30)  # text inchis, mai putin pe furtuna
        if cond == "furtuna":
            color = (240, 240, 240)
        draw_text(self.screen, f"Scor: {self.score}", 34, color, (15, 12), False)
        draw_text(self.screen, f"Vieti: {self.lives}", 34, color, (15, 46), False)
        city_text = self.city
        if self.demo:
            city_text = self.city + " (demo)"
        draw_text(self.screen, city_text, 28, color, (15, 82), False)
        draw_text(self.screen, str(self.weather), 24, color, (15, 108), False)
        draw_text(self.screen, "Vreme demo: tastele 1-5  |  Esc: meniu", 22, color, (WIDTH // 2, HEIGHT - 12))
        pygame.display.flip()  # arata cadrul pe ecran

    # Bucla jocului; intoarce ("menu", None) sau ("over", rezultatul partidei)
    def run(self):
        while True:
            self.clock.tick(60)  # 60 de cadre pe secunda
            if self.handle_events() == "menu":
                return "menu", None
            self.update()
            self.draw()
            if self.lives <= 0:
                # se salveaza vremea de la final, cea care a influentat jocul
                return "over", {
                    "score": self.score,
                    "city": self.city,
                    "condition": self.weather.condition,
                    "temperature": self.weather.temperature,
                    "wind": self.weather.wind,
                }
