"""Elemente de interfata si ecranele jocului: meniu, alegerea orasului,
high scores, game over. Fiecare ecran are propria bucla si intoarce o alegere."""
import sys

import pygame

from entities import WIDTH, HEIGHT

BG = (24, 28, 40)
WHITE = (240, 240, 240)
GREY = (150, 155, 165)
BLUE = (60, 110, 220)
BLUE_HOVER = (90, 140, 250)
INPUT_BG = (250, 250, 250)

_fonts = {}


def get_font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.SysFont(None, size)
    return _fonts[size]


def quit_app():
    pygame.quit()
    sys.exit()


def draw_text(screen, text, size, color, center=None, topleft=None):
    surf = get_font(size).render(str(text), True, color)
    rect = surf.get_rect()
    if center is not None:
        rect.center = center
    elif topleft is not None:
        rect.topleft = topleft
    screen.blit(surf, rect)
    return rect


class Button:
    def __init__(self, text, center, size=(240, 50)):
        self.text = text
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center

    def draw(self, screen):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, BLUE_HOVER if hover else BLUE, self.rect, border_radius=10)
        draw_text(screen, self.text, 30, WHITE, center=self.rect.center)

    def clicked(self, event):
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


class TextInput:
    def __init__(self, center, size=(360, 48), text="", max_len=30):
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center
        self.text = text
        self.max_len = max_len

    def handle(self, event):
        """Intoarce True cand se apasa Enter."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return True
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif (
                event.unicode
                and event.unicode.isprintable()
                and len(self.text) < self.max_len
            ):
                self.text += event.unicode
        return False

    def draw(self, screen):
        pygame.draw.rect(screen, INPUT_BG, self.rect, border_radius=8)
        caret = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        draw_text(screen, self.text + caret, 32, (20, 20, 20), center=self.rect.center)


def show_message(screen, text):
    """Mesaj scurt pe ecran (ex: 'Loading weather...')."""
    screen.fill(BG)
    draw_text(screen, text, 36, WHITE, center=(WIDTH // 2, HEIGHT // 2))
    pygame.display.flip()
    pygame.event.pump()


def main_menu(screen, clock):
    """Intoarce 'play', 'scores' sau 'quit'."""
    buttons = {
        "play": Button("Play", (WIDTH // 2, 270)),
        "scores": Button("High scores", (WIDTH // 2, 340)),
        "quit": Button("Quit", (WIDTH // 2, 410)),
    }
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            for name, button in buttons.items():
                if button.clicked(event):
                    return name
        screen.fill(BG)
        draw_text(screen, "WEATHER DASH", 80, WHITE, center=(WIDTH // 2, 130))
        draw_text(screen, "Catch the coins. Dodge the rocks. Mind the weather.",
                  28, GREY, center=(WIDTH // 2, 190))
        for button in buttons.values():
            button.draw(screen)
        pygame.display.flip()


def city_select(screen, clock):
    """Intoarce numele orasului ales sau None (Esc / Back)."""
    presets = ["Bucharest", "Tokyo", "Reykjavik", "Dubai"]
    preset_buttons = [
        Button(name, (WIDTH // 2 - 270 + i * 180, 290), size=(165, 44))
        for i, name in enumerate(presets)
    ]
    text_input = TextInput((WIDTH // 2, 200), text="Bucharest")
    start = Button("Start", (WIDTH // 2, 400))
    back = Button("Back", (WIDTH // 2, 465), size=(160, 44))
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None
            if text_input.handle(event) and text_input.text.strip():
                return text_input.text.strip()
            for button in preset_buttons:
                if button.clicked(event):
                    return button.text
            if start.clicked(event) and text_input.text.strip():
                return text_input.text.strip()
            if back.clicked(event):
                return None
        screen.fill(BG)
        draw_text(screen, "Choose a city", 56, WHITE, center=(WIDTH // 2, 100))
        draw_text(screen, "Type a name and press Enter, or pick one:", 26, GREY,
                  center=(WIDTH // 2, 150))
        text_input.draw(screen)
        for button in preset_buttons:
            button.draw(screen)
        start.draw(screen)
        back.draw(screen)
        pygame.display.flip()


def highscores_screen(screen, clock, scores):

    top = sorted(scores, key=lambda s: s["score"], reverse=True)[:10]
    back = Button("Back", (WIDTH // 2, HEIGHT - 60), size=(160, 44))
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            if back.clicked(event):
                return
        screen.fill(BG)
        draw_text(screen, "High scores", 60, WHITE, center=(WIDTH // 2, 60))
        if not top:
            draw_text(screen, "No games played yet.", 32, GREY,
                      center=(WIDTH // 2, HEIGHT // 2))
        for i, s in enumerate(top):
            line = f"{i + 1:>2}.  {s['score']:>5}   {s['city']}   {s['weather']}   {s['date']}"
            draw_text(screen, line, 30, WHITE, topleft=(150, 120 + i * 40))
        back.draw(screen)
        pygame.display.flip()


def game_over_screen(screen, clock, result):
    """Intoarce 'again', 'stats' sau 'menu'."""
    buttons = {
        "again": Button("Play again", (WIDTH // 2, 380)),
        "stats": Button("Stats charts", (WIDTH // 2, 445)),
        "menu": Button("Menu", (WIDTH // 2, 510)),
    }
    info = (
        f"{result['city']}  |  {result['condition'].upper()}  |  "
        f"{result['temperature']} C  |  wind {result['wind']} km/h"
    )
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            for name, button in buttons.items():
                if button.clicked(event):
                    return name
        screen.fill(BG)
        draw_text(screen, "GAME OVER", 80, WHITE, center=(WIDTH // 2, 110))
        draw_text(screen, f"Score: {result['score']}", 56, (255, 200, 0),
                  center=(WIDTH // 2, 210))
        draw_text(screen, "Weather during this run:", 28, GREY, center=(WIDTH // 2, 275))
        draw_text(screen, info, 32, WHITE, center=(WIDTH // 2, 315))
        for button in buttons.values():
            button.draw(screen)
        pygame.display.flip()
