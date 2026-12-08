import sys

import pygame

from entities import WIDTH, HEIGHT

BG = (24, 28, 40)
WHITE = (240, 240, 240)
GREY = (150, 155, 165)
BLUE = (60, 110, 220)
BLUE_HOVER = (90, 140, 250)

fonts = {}  # fonturile deja create, dupa marime


# Scrie un text pe ecran; pos e centrul textului, sau coltul stanga-sus daca center=False
def draw_text(screen, text, size, color, pos, center=True):
    if size not in fonts:
        fonts[size] = pygame.font.SysFont(None, size)
    surf = fonts[size].render(str(text), True, color)
    rect = surf.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    screen.blit(surf, rect)


# Inchide pygame si opreste programul
def quit_app():
    pygame.quit()
    sys.exit()


# Un buton dreptunghiular cu text
class Button:
    # Creeaza butonul cu textul, centrul (x, y) si dimensiunea date
    def __init__(self, text, x, y, w=240, h=50):
        self.text = text
        self.rect = pygame.Rect(0, 0, w, h)
        self.rect.center = (x, y)

    # Deseneaza butonul, mai deschis cand mouse-ul e deasupra lui
    def draw(self, screen):
        color = BLUE
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            color = BLUE_HOVER
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        draw_text(screen, self.text, 30, WHITE, self.rect.center)

    # Intoarce True daca evenimentul e un click stanga pe buton
    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.rect.collidepoint(event.pos))


# Afiseaza un mesaj pe tot ecranul, de exemplu cat se incarca vremea
def show_message(screen, text):
    screen.fill(BG)
    draw_text(screen, text, 36, WHITE, (WIDTH // 2, HEIGHT // 2))
    pygame.display.flip()
    pygame.event.pump()  # fereastra ramane activa cat timp asteptam


# Meniul principal; intoarce "play", "scores" sau "quit"
def main_menu(screen, clock):
    buttons = {
        "play": Button("Joaca", WIDTH // 2, 270),
        "scores": Button("Scoruri", WIDTH // 2, 340),
        "quit": Button("Iesire", WIDTH // 2, 410),
    }
    while True:
        clock.tick(60)  # maxim 60 de cadre pe secunda
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            for name in buttons:
                if buttons[name].clicked(event):
                    return name
        screen.fill(BG)
        draw_text(screen, "WEATHER DASH", 80, WHITE, (WIDTH // 2, 130))
        draw_text(screen, "Prinde monedele. Fereste-te de pietre. Ai grija la vreme.", 28, GREY,
                  (WIDTH // 2, 190))
        for name in buttons:
            buttons[name].draw(screen)
        pygame.display.flip()


# Ecranul de alegere a orasului; intoarce numele orasului sau "" daca renunta
def city_select(screen, clock):
    text = "Bucharest"  # textul scris in casuta
    names = ["Bucharest", "Tokyo", "Reykjavik", "Dubai"]
    presets = []
    for i in range(len(names)):
        presets.append(Button(names[i], 130 + i * 180, 290, 165, 44))
    start = Button("Start", WIDTH // 2, 400)
    back = Button("Inapoi", WIDTH // 2, 465, 160, 44)
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return ""
                elif event.key == pygame.K_RETURN:
                    if text.strip() != "":
                        return text.strip()
                elif event.key == pygame.K_BACKSPACE:
                    text = text[:-1]  # sterge ultima litera
                elif event.unicode != "" and len(text) < 30:
                    text += event.unicode  # adauga litera apasata
            for button in presets:
                if button.clicked(event):
                    return button.text
            if start.clicked(event) and text.strip() != "":
                return text.strip()
            if back.clicked(event):
                return ""
        screen.fill(BG)
        draw_text(screen, "Alege un oras", 56, WHITE, (WIDTH // 2, 100))
        draw_text(screen, "Scrie un nume si apasa Enter, sau alege unul:", 26, GREY, (WIDTH // 2, 150))
        pygame.draw.rect(screen, (250, 250, 250), pygame.Rect(220, 176, 360, 48), border_radius=8)
        draw_text(screen, text + "|", 32, (20, 20, 20), (WIDTH // 2, 200))
        for button in presets:
            button.draw(screen)
        start.draw(screen)
        back.draw(screen)
        pygame.display.flip()


# Ecranul cu cele mai bune scoruri; scores e lista de obiecte Score de la top_scores()
def highscores_screen(screen, clock, scores):
    back = Button("Inapoi", WIDTH // 2, HEIGHT - 60, 160, 44)
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            if back.clicked(event):
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
        screen.fill(BG)
        draw_text(screen, "Cele mai bune scoruri", 60, WHITE, (WIDTH // 2, 60))
        if len(scores) == 0:
            draw_text(screen, "Inca nu s-a jucat nicio partida.", 32, GREY, (WIDTH // 2, HEIGHT // 2))
        for i in range(len(scores)):
            # f"{scores[i]}" apeleaza __str__ din Score, ex: "150 pts - Dubai (senin)"
            draw_text(screen, f"{i + 1}. {scores[i]}", 30, WHITE, (120, 120 + i * 40), False)
            draw_text(screen, scores[i].date, 26, GREY, (560, 122 + i * 40), False)
        back.draw(screen)
        pygame.display.flip()


# Ecranul de final cu scorul si vremea partidei; intoarce "again", "stats" sau "menu"
def game_over_screen(screen, clock, result):
    buttons = {
        "again": Button("Joaca din nou", WIDTH // 2, 380),
        "stats": Button("Grafice", WIDTH // 2, 445),
        "menu": Button("Meniu", WIDTH // 2, 510),
    }
    info = f"{result['city']}  |  {result['condition']}  |  {result['temperature']} C  |  vant {result['wind']} km/h"
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            for name in buttons:
                if buttons[name].clicked(event):
                    return name
        screen.fill(BG)
        draw_text(screen, "JOC TERMINAT", 80, WHITE, (WIDTH // 2, 110))
        draw_text(screen, f"Scor: {result['score']}", 56, (255, 200, 0), (WIDTH // 2, 210))
        draw_text(screen, "Vremea din timpul partidei:", 28, GREY, (WIDTH // 2, 275))
        draw_text(screen, info, 32, WHITE, (WIDTH // 2, 315))
        for name in buttons:
            buttons[name].draw(screen)
        pygame.display.flip()
