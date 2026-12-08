import random

import pygame

# Dimensiunile ferestrei, folosite si in celelalte fisiere
WIDTH = 800
HEIGHT = 600
PLAYER_SPEED = 9  # viteza maxima a jucatorului, in pixeli pe cadru


# Clasa de baza pentru orice obiect din joc: are pozitie, dimensiune si culoare
class Entity:
    # Salveaza pozitia, dimensiunea si culoarea obiectului
    def __init__(self, x, y, w, h, color):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.color = color

    # Intoarce dreptunghiul obiectului, folosit la coliziuni si la desenare
    def get_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    # Deseneaza obiectul ca un dreptunghi colorat
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.get_rect(), border_radius=6)


# Jucatorul, care se misca stanga-dreapta
class Player(Entity):
    # Pune jucatorul la mijloc, jos pe ecran
    def __init__(self):
        super().__init__(WIDTH // 2 - 35, HEIGHT - 50, 70, 24, (40, 90, 200))
        self.vx = 0  # viteza curenta pe orizontala

    # Misca jucatorul dupa tastele apasate; cu alunecare mica (ninsoare) aluneca
    def update(self, keys, alunecare):
        direction = 0  # -1 = stanga, 0 = sta, 1 = dreapta
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction = 1

        # viteza se apropie de cea dorita cu o fractiune (alunecare) la fiecare cadru
        target = direction * PLAYER_SPEED
        self.vx += (target - self.vx) * alunecare
        self.x += self.vx

        # jucatorul nu iese din ecran
        if self.x < 0:
            self.x = 0
        if self.x > WIDTH - self.w:
            self.x = WIDTH - self.w


# Orice obiect care cade din cer (moneda, stea sau piatra)
class FallingObject(Entity):
    is_hazard = False  # True doar la pietre
    value = 0  # punctele primite cand il prinzi

    # Creeaza obiectul la un x aleator, chiar deasupra ecranului
    def __init__(self, size, color, speed):
        super().__init__(random.randrange(WIDTH - size), -size, size, size, color)
        self.speed = speed

    # Muta obiectul in jos si lateral, dupa viteza de cadere si vantul din vreme
    def update(self, fall_mult, drift):
        self.y += self.speed * fall_mult
        self.x += drift
        if self.x < 0:
            self.x = 0
        if self.x > WIDTH - self.w:
            self.x = WIDTH - self.w


# Moneda: da 10 puncte
class Coin(FallingObject):
    value = 10

    # Creeaza o moneda galbena cu viteza de baza aleatoare
    def __init__(self):
        super().__init__(28, (255, 200, 0), random.randrange(3, 6))

    # Deseneaza moneda ca o elipsa
    def draw(self, screen):
        pygame.draw.ellipse(screen, self.color, self.get_rect())


# Steaua: o moneda mai rara, care da 30 de puncte
class Star(Coin):
    value = 30

    # Creeaza o moneda si ii schimba culoarea
    def __init__(self):
        super().__init__()
        self.color = (255, 240, 120)


# Piatra: daca o atingi, pierzi o viata
class Hazard(FallingObject):
    is_hazard = True

    # Creeaza o piatra gri cu viteza de baza aleatoare
    def __init__(self):
        super().__init__(34, (90, 90, 100), random.randrange(3, 6))

    # Deseneaza piatra ca o elipsa gri cu contur rosu
    def draw(self, screen):
        pygame.draw.ellipse(screen, self.color, self.get_rect())
        pygame.draw.ellipse(screen, (200, 50, 50), self.get_rect(), 3)
