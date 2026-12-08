import os
import random

import pygame

# Dimensiunea ferestrei (o importa si celelalte fisiere).
WIDTH, HEIGHT = 800, 600

# Viteza maxima a jucatorului, in pixeli pe cadru.
PLAYER_SPEED = 9

# Folderul assets/ se afla langa acest fisier.
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# Cache: fiecare imagine se incarca de pe disc o singura data, nu la fiecare cadru.
_image_cache = {}


def load_image(name, size):
    """Incarca o imagine din assets/ la dimensiunea ceruta, sau intoarce None daca nu exista."""
    key = (name, size)
    if key in _image_cache:
        return _image_cache[key]
    path = os.path.join(ASSETS_DIR, name)
    image = None
    if os.path.exists(path):
        try:
            image = pygame.transform.smoothscale(
                pygame.image.load(path).convert_alpha(), size
            )
        except pygame.error:
            image = None
    _image_cache[key] = image
    return image


class Entity:
    """Clasa de baza: orice obiect din joc are pozitie, dimensiune si culoare."""

    # Numele fisierului imagine din assets/ (clasele copil il suprascriu).
    image_name = None

    def __init__(self, x, y, w, h, color):
        """Retine pozitia, dimensiunea si culoarea si creeaza dreptunghiul de coliziune."""
        # Pozitia e float, ca sa putem face miscari mai mici de un pixel.
        self.x = float(x)
        self.y = float(y)
        self.w = w
        self.h = h
        self.color = color
        # Rect-ul este "caseta" folosita la coliziuni si la desenare.
        self.rect = pygame.Rect(int(x), int(y), w, h)

    def sync(self):
        """Muta dreptunghiul de coliziune la pozitia curenta (x, y)."""
        self.rect.topleft = (int(self.x), int(self.y))

    def update(self, *args, **kwargs):
        """Actualizeaza obiectul intr-un cadru (clasele copil o suprascriu)."""
        self.sync()

    def draw(self, screen):
        """Deseneaza imaginea din assets/, iar daca nu exista, o forma simpla."""
        image = load_image(self.image_name, (self.w, self.h)) if self.image_name else None
        if image:
            screen.blit(image, self.rect)
        else:
            self.draw_shape(screen)

    def draw_shape(self, screen):
        """Deseneaza forma implicita (dreptunghi); fiecare clasa copil o suprascrie."""
        pygame.draw.rect(screen, self.color, self.rect, border_radius=6)


class Player(Entity):
    """Jucatorul: se misca stanga-dreapta, iar pe ninsoare aluneca."""

    image_name = "player.png"

    def __init__(self):
        """Pune jucatorul la mijloc, jos pe ecran, cu viteza 0."""
        super().__init__(WIDTH // 2 - 35, HEIGHT - 50, 70, 24, (40, 90, 200))
        self.vx = 0.0  # viteza curenta pe orizontala

    def update(self, keys, alunecare=1.0):
        """Misca jucatorul dupa taste; alunecare 1.0 = normal, 0.3 = alunecos (ninsoare)."""
        # Directia: -1 (stanga), 0 (stam), 1 (dreapta). True/False se comporta ca 1/0.
        direction = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        target_vx = direction * PLAYER_SPEED
        # Viteza se apropie de tinta cu o fractiune (alunecare) la fiecare cadru.
        self.vx += (target_vx - self.vx) * alunecare
        self.x += self.vx

        # Nu lasam jucatorul sa iasa din ecran.
        if self.x < 0:
            self.x = 0
            self.vx = 0
        elif self.x > WIDTH - self.w:
            self.x = WIDTH - self.w
            self.vx = 0
        self.sync()


class FallingObject(Entity):
    """Orice cade din cer; vremea schimba viteza de cadere si deriva laterala."""

    def __init__(self, size, color, speed):
        """Creeaza obiectul la o pozitie orizontala aleatoare, chiar deasupra ecranului."""
        super().__init__(random.randint(0, WIDTH - size), -size, size, size, color)
        self.speed = speed  # viteza de baza; vremea o inmulteste in update()

    def update(self, speed_mult=1.0, drift=0.0):
        """Muta obiectul in jos (inmultit cu vremea) si lateral (vantul)."""
        self.y += self.speed * speed_mult
        self.x += drift
        # Obiectul ramane in ecran pe orizontala.
        self.x = max(0, min(WIDTH - self.w, self.x))
        self.sync()

    @property
    def off_screen(self):
        """True cand obiectul a cazut sub marginea de jos si poate fi sters."""
        return self.y > HEIGHT


class Coin(FallingObject):
    """Moneda: obiect bun care da puncte (mosteneste FallingObject)."""

    value = 10  # puncte primite cand o prinzi
    image_name = "coin.png"

    def __init__(self):
        """Creeaza o moneda cu viteza de baza aleatoare."""
        super().__init__(28, (255, 200, 0), random.uniform(3, 5))

    def draw_shape(self, screen):
        """Deseneaza moneda ca o elipsa galbena cu contur."""
        pygame.draw.ellipse(screen, self.color, self.rect)
        pygame.draw.ellipse(screen, (200, 150, 0), self.rect, 3)


class Star(Coin):
    """Steaua: moneda rara care valoreaza mai mult (mosteneste Coin)."""

    value = 30
    image_name = "star.png"

    def __init__(self):
        """Creeaza o stea (o moneda cu alta culoare si valoare)."""
        super().__init__()
        self.color = (255, 240, 120)

    def draw_shape(self, screen):
        """Deseneaza steaua ca un romb cu contur."""
        cx, cy = self.rect.center
        r = self.w // 2
        points = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, (220, 180, 40), points, 2)


class Hazard(FallingObject):
    """Pericolul (piatra): daca il atingi pierzi o viata."""

    image_name = "rock.png"

    def __init__(self):
        """Creeaza o piatra cu viteza de baza aleatoare."""
        super().__init__(34, (90, 90, 100), random.uniform(3, 5.5))

    def draw_shape(self, screen):
        """Deseneaza piatra ca o elipsa gri cu contur rosu."""
        pygame.draw.ellipse(screen, self.color, self.rect)
        pygame.draw.ellipse(screen, (200, 50, 50), self.rect, 3)
