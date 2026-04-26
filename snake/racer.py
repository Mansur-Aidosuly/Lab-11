import pygame
import sys
import random, time
from pygame.locals import *

pygame.init()
pygame.mixer.init()

pygame.mixer.music.load('sounds/driving.wav')
pygame.mixer.music.play(-1)

# ---------------- SETTINGS ----------------
WIDTH = 400
HEIGHT = 600

BASE_SPEED = 5
SPEED = BASE_SPEED
BG_SPEED = SPEED  # background scroll speed

SCORE = 0
COINS_COLLECTED = 0
COINS_FOR_SPEED = 5  # increase difficulty every N coins

FPS = pygame.time.Clock()

font = pygame.font.SysFont("serif", 60)
font_small = pygame.font.SysFont("serif", 20)

game_over = font.render("Game Over", True, (0, 0, 0))

background = pygame.image.load("images/AnimatedStreet.png")

SURFACE = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game")

# ---------- BACKGROUND SCROLL ----------
bg_y1 = 0
bg_y2 = -HEIGHT


# ---------------- ENEMY ----------------
class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("images/Enemy.png")
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(40, WIDTH - 40), 0)

    def move(self):
        global SCORE
        self.rect.move_ip(0, SPEED + 2)

        if self.rect.top > HEIGHT:
            SCORE += 1
            self.rect.top = 0
            self.rect.center = (random.randint(40, WIDTH - 40), 0)


# ---------------- PLAYER ----------------
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("images/Player.png")
        self.rect = self.image.get_rect()
        self.rect.center = (160, 520)

    def move(self):
        pressed_keys = pygame.key.get_pressed()

        if self.rect.left > 0 and pressed_keys[K_LEFT]:
            self.rect.move_ip(-5, 0)

        if self.rect.right < WIDTH and pressed_keys[K_RIGHT]:
            self.rect.move_ip(5, 0)


# ---------------- COIN ----------------
class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        # random value
        self.value = random.choice([1, 2, 3])

        size_map = {1: 40, 2: 50, 3: 60}
        size = size_map[self.value]

        self.image = pygame.image.load("images/coin.png")
        self.image = pygame.transform.scale(self.image, (size, size))

        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(40, WIDTH - 40), 0)

        self.font = pygame.font.SysFont("serif", 18)

    def move(self):
        self.rect.move_ip(0, SPEED - 2)

        if self.rect.top > HEIGHT:
            self.respawn()

    def respawn(self):
        self.value = random.choice([1, 2, 3])
        self.rect.top = 0
        self.rect.center = (random.randint(40, WIDTH - 40), 0)

    def draw(self, surface):
        surface.blit(self.image, self.rect)

        # draw value on coin
        text = self.font.render(str(self.value), True, (0, 0, 0))
        surface.blit(text, text.get_rect(center=self.rect.center))


# ---------------- OBJECTS ----------------
PLAYER = Player()
ENEMY = Enemy()
COIN = Coin()

enemies = pygame.sprite.Group(ENEMY)
coins = pygame.sprite.Group(COIN)

all_sprites = pygame.sprite.Group(PLAYER, ENEMY, COIN)


# ---------------- MAIN LOOP ----------------
running = True
while running:
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    # ---------- SCROLLING BACKGROUND ----------
    SURFACE.blit(background, (0, bg_y1))
    SURFACE.blit(background, (0, bg_y2))

    bg_y1 += BG_SPEED
    bg_y2 += BG_SPEED

    if bg_y1 >= HEIGHT:
        bg_y1 = -HEIGHT

    if bg_y2 >= HEIGHT:
        bg_y2 = -HEIGHT

    # ---------- UI ----------
    score_text = font_small.render("Score: " + str(SCORE), True, (0, 0, 0))
    SURFACE.blit(score_text, (10, 10))

    coins_text = font_small.render("Coins: " + str(COINS_COLLECTED), True, (0, 0, 0))
    SURFACE.blit(coins_text, (10, 30))

    # ---------- UPDATE SPRITES ----------
    for entity in all_sprites:
        if isinstance(entity, Coin):
            entity.draw(SURFACE)
        else:
            SURFACE.blit(entity.image, entity.rect)

        entity.move()

    # ---------- COLLISION: ENEMY ----------
    if pygame.sprite.spritecollideany(PLAYER, enemies):
        pygame.mixer.Sound('sounds/crash.wav').play()
        time.sleep(0.5)

        SURFACE.fill((0, 0, 0))
        SURFACE.blit(game_over, (30, 250))
        pygame.display.update()

        for entity in all_sprites:
            entity.kill()

        pygame.mixer.music.stop()
        time.sleep(2)
        pygame.quit()
        sys.exit()

    # ---------- COLLISION: COINS ----------
    hit_coins = pygame.sprite.spritecollide(PLAYER, coins, True)

    for coin in hit_coins:
        COINS_COLLECTED += coin.value

        # increase speed every N coins
        if COINS_COLLECTED % COINS_FOR_SPEED == 0:
            SPEED += 1
            BG_SPEED = SPEED  # sync background

        # spawn new coin
        new_coin = Coin()
        coins.add(new_coin)
        all_sprites.add(new_coin)

    pygame.display.update()
    FPS.tick(60)