
import os
import random
import pygame

WIDTH, HEIGHT = 800, 600

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_image_cache = {}


def load_image(name, size):
    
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
    """Clasa de baza: pozitie, dimensiune, desenare."""

    image_name = None

    def __init__(self, x, y, w, h, color):
        self.x = float(x)
        self.y = float(y)
        self.w = w
        self.h = h
        self.color = color
        self.rect = pygame.Rect(int(x), int(y), w, h)

    def sync(self):
        
        """Muta dreptunghiul de coliziune la pozitia curenta."""
        self.rect.topleft = (int(self.x), int(self.y))

    def update(self, *args, **kwargs):
        self.sync()

    def draw(self, screen):
        image = load_image(self.image_name, (self.w, self.h)) if self.image_name else None
        if image:
            screen.blit(image, self.rect)
        else:
            self.draw_shape(screen)

    def draw_shape(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=6)


class Player(Entity):
  

    image_name = "player.png"
    ACCEL = 2.0
    MAX_SPEED = 9.0

    def __init__(self):
        super().__init__(WIDTH // 2 - 35, HEIGHT - 50, 70, 24, (40, 90, 200))
        self.vx = 0.0

    def update(self, keys, friction=0.80):
        # friction mic (0.80) = se opreste repede; mare (0.96) = alunecos, ca pe zapada
        direction = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        self.vx += direction * self.ACCEL
        self.vx *= friction
        self.vx = max(-self.MAX_SPEED, min(self.MAX_SPEED, self.vx))
        self.x += self.vx
        if self.x < 0:
            self.x = 0
            self.vx = 0
        elif self.x > WIDTH - self.w:
            self.x = WIDTH - self.w
            self.vx = 0
        self.sync()


class FallingObject(Entity):
    """Orice cade din cer. Vremea schimba viteza si deriva laterala."""

    def __init__(self, size, color, speed):
        super().__init__(random.randint(0, WIDTH - size), -size, size, size, color)
        self.speed = speed

    def update(self, speed_mult=1.0, drift=0.0):
        self.y += self.speed * speed_mult
        self.x += drift
        self.x = max(0, min(WIDTH - self.w, self.x))
        self.sync()

    @property
    def off_screen(self):
        return self.y > HEIGHT


class Coin(FallingObject):
    value = 10
    image_name = "coin.png"

    def __init__(self):
        super().__init__(28, (255, 200, 0), random.uniform(3, 5))

    def draw_shape(self, screen):
        pygame.draw.ellipse(screen, self.color, self.rect)
        pygame.draw.ellipse(screen, (200, 150, 0), self.rect, 3)


class Star(Coin):
    """Moneda rara, valoreaza mai mult."""

    value = 30
    image_name = "star.png"

    def __init__(self):
        super().__init__()
        self.color = (255, 240, 120)

    def draw_shape(self, screen):
        cx, cy = self.rect.center
        r = self.w // 2
        pygame.draw.polygon(
            screen,
            self.color,
            [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
        )
        pygame.draw.polygon(
            screen,
            (220, 180, 40),
            [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
            2,
        )


class Hazard(FallingObject):
    """Pericol: iti ia o viata."""

    image_name = "rock.png"

    def __init__(self):
        super().__init__(34, (90, 90, 100), random.uniform(3, 5.5))

    def draw_shape(self, screen):
        pygame.draw.ellipse(screen, self.color, self.rect)
        pygame.draw.ellipse(screen, (200, 50, 50), self.rect, 3)
