import sys

import pygame

from entities import WIDTH, HEIGHT

# Culorile interfetei (RGB).
BG = (24, 28, 40)
WHITE = (240, 240, 240)
GREY = (150, 155, 165)
BLUE = (60, 110, 220)
BLUE_HOVER = (90, 140, 250)
INPUT_BG = (250, 250, 250)

# Cache pentru fonturi: cream fiecare marime o singura data.
_fonts = {}


def get_font(size):
    """Intoarce fontul de marimea ceruta (il creeaza doar prima data)."""
    if size not in _fonts:
        _fonts[size] = pygame.font.SysFont(None, size)
    return _fonts[size]


def quit_app():
    """Inchide pygame si programul."""
    pygame.quit()
    sys.exit()


def draw_text(screen, text, size, color, center=None, topleft=None):
    """Deseneaza un text, centrat intr-un punct sau cu coltul stanga-sus acolo."""
    surf = get_font(size).render(str(text), True, color)
    rect = surf.get_rect()
    if center is not None:
        rect.center = center
    elif topleft is not None:
        rect.topleft = topleft
    screen.blit(surf, rect)
    return rect


class Button:
    """Un buton dreptunghiular care se coloreaza mai deschis cand treci mouse-ul peste el."""

    def __init__(self, text, center, size=(240, 50)):
        """Creeaza butonul cu textul, centrul si dimensiunea date."""
        self.text = text
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center

    def draw(self, screen):
        """Deseneaza butonul (mai deschis daca mouse-ul e deasupra lui)."""
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, BLUE_HOVER if hover else BLUE, self.rect, border_radius=10)
        draw_text(screen, self.text, 30, WHITE, center=self.rect.center)

    def clicked(self, event):
        """True daca evenimentul este un click stanga in interiorul butonului."""
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


class TextInput:
    """Casuta in care jucatorul scrie numele orasului."""

    def __init__(self, center, size=(360, 48), text="", max_len=30):
        """Creeaza casuta cu un text de inceput si o lungime maxima."""
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center
        self.text = text
        self.max_len = max_len

    def handle(self, event):
        """Proceseaza o tasta apasata; intoarce True cand se apasa Enter."""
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
        """Deseneaza casuta si textul scris, cu un cursor care clipeste."""
        pygame.draw.rect(screen, INPUT_BG, self.rect, border_radius=8)
        # Cursorul "|" apare jumatate de secunda, apoi dispare jumatate de secunda.
        caret = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        draw_text(screen, self.text + caret, 32, (20, 20, 20), center=self.rect.center)


def show_message(screen, text):
    """Afiseaza un mesaj scurt pe tot ecranul (ex: cat timp se incarca vremea)."""
    screen.fill(BG)
    draw_text(screen, text, 36, WHITE, center=(WIDTH // 2, HEIGHT // 2))
    pygame.display.flip()
    pygame.event.pump()  # ca Windows sa nu considere fereastra "blocata"


def main_menu(screen, clock):
    """Afiseaza meniul principal si intoarce 'play', 'scores' sau 'quit'."""
    buttons = {
        "play": Button("Joaca", (WIDTH // 2, 270)),
        "scores": Button("Scoruri", (WIDTH // 2, 340)),
        "quit": Button("Iesire", (WIDTH // 2, 410)),
    }
    while True:
        clock.tick(60)  # maxim 60 de cadre pe secunda
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            for name, button in buttons.items():
                if button.clicked(event):
                    return name
        screen.fill(BG)
        draw_text(screen, "WEATHER DASH", 80, WHITE, center=(WIDTH // 2, 130))
        draw_text(screen, "Prinde monedele. Fereste-te de pietre. Ai grija la vreme.",
                  28, GREY, center=(WIDTH // 2, 190))
        for button in buttons.values():
            button.draw(screen)
        pygame.display.flip()


def city_select(screen, clock):
    """Afiseaza alegerea orasului si intoarce numele ales sau None (Esc / Inapoi)."""
    presets = ["Bucharest", "Tokyo", "Reykjavik", "Dubai"]
    preset_buttons = [
        Button(name, (WIDTH // 2 - 270 + i * 180, 290), size=(165, 44))
        for i, name in enumerate(presets)
    ]
    text_input = TextInput((WIDTH // 2, 200), text="Bucharest")
    start = Button("Start", (WIDTH // 2, 400))
    back = Button("Inapoi", (WIDTH // 2, 465), size=(160, 44))
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_app()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None
            # Enter in casuta de text = alegem orasul scris (daca nu e gol).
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
        draw_text(screen, "Alege un oras", 56, WHITE, center=(WIDTH // 2, 100))
        draw_text(screen, "Scrie un nume si apasa Enter, sau alege unul:", 26, GREY,
                  center=(WIDTH // 2, 150))
        text_input.draw(screen)
        for button in preset_buttons:
            button.draw(screen)
        start.draw(screen)
        back.draw(screen)
        pygame.display.flip()


def highscores_screen(screen, clock, scores):
    """Afiseaza lista de obiecte Score (de la top_scores) pana apesi Esc sau Inapoi."""
    back = Button("Inapoi", (WIDTH // 2, HEIGHT - 60), size=(160, 44))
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
        draw_text(screen, "Cele mai bune scoruri", 60, WHITE, center=(WIDTH // 2, 60))
        if not scores:
            draw_text(screen, "Inca nu s-a jucat nicio partida.", 32, GREY,
                      center=(WIDTH // 2, HEIGHT // 2))
        for i, s in enumerate(scores):
            y = 120 + i * 40
            # str(s) arata ceva de genul "150 pts - Dubai (senin)".
            draw_text(screen, f"{i + 1}. {s}", 30, WHITE, topleft=(120, y))
            draw_text(screen, s.date, 26, GREY, topleft=(560, y + 2))
        back.draw(screen)
        pygame.display.flip()


def game_over_screen(screen, clock, result):
    """Afiseaza scorul si vremea partidei; intoarce 'again', 'stats' sau 'menu'."""
    buttons = {
        "again": Button("Joaca din nou", (WIDTH // 2, 380)),
        "stats": Button("Grafice", (WIDTH // 2, 445)),
        "menu": Button("Meniu", (WIDTH // 2, 510)),
    }
    info = (
        f"{result['city']}  |  {result['condition'].upper()}  |  "
        f"{result['temperature']} C  |  vant {result['wind']} km/h"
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
        draw_text(screen, "JOC TERMINAT", 80, WHITE, center=(WIDTH // 2, 110))
        draw_text(screen, f"Scor: {result['score']}", 56, (255, 200, 0),
                  center=(WIDTH // 2, 210))
        draw_text(screen, "Vremea din timpul partidei:", 28, GREY, center=(WIDTH // 2, 275))
        draw_text(screen, info, 32, WHITE, center=(WIDTH // 2, 315))
        for button in buttons.values():
            button.draw(screen)
        pygame.display.flip()
