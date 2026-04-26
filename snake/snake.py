import pygame
import sys
import random

pygame.init()

# Screen
WIDTH, HEIGHT = 600, 600
CELL_SIZE = 20

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)

clock = pygame.time.Clock()
FPS = 10

font = pygame.font.SysFont("Arial", 20)

# Snake
snake = [(100, 100), (80, 100), (60, 100)]
direction = (CELL_SIZE, 0)

score = 0


# ---------- NORMAL APPLE ----------
def spawn_apple():
    size = random.choice([10, 20, 30])

    if size == 10:
        value = 3
    elif size == 20:
        value = 2
    else:
        value = 1

    x = random.randrange(0, WIDTH - size, CELL_SIZE)
    y = random.randrange(0, HEIGHT - size, CELL_SIZE)

    return {"pos": (x, y), "size": size, "value": value}


# ---------- BONUS APPLE ----------
def spawn_bonus():
    size = 20
    value = 5  

    x = random.randrange(0, WIDTH - size, CELL_SIZE)
    y = random.randrange(0, HEIGHT - size, CELL_SIZE)

    lifetime = 50  # frames (~5 seconds at FPS=10)

    return {"pos": (x, y), "size": size, "value": value, "time": lifetime}


apple = spawn_apple()
bonus = None  # no bonus at start


# ================= GAME LOOP =================
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                direction = (0, -CELL_SIZE)
            elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                direction = (0, CELL_SIZE)
            elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                direction = (-CELL_SIZE, 0)
            elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                direction = (CELL_SIZE, 0)

    # Move snake
    head_x, head_y = snake[0]
    new_head = (head_x + direction[0], head_y + direction[1])

    # Wall collision
    if (
        new_head[0] < 0 or new_head[0] >= WIDTH or
        new_head[1] < 0 or new_head[1] >= HEIGHT
    ):
        pygame.quit()
        sys.exit()

    snake.insert(0, new_head)

    # ---------- NORMAL APPLE COLLISION ----------
    ax, ay = apple["pos"]
    size = apple["size"]

    ate = False

    if ax <= new_head[0] < ax + size and ay <= new_head[1] < ay + size:
        score += apple["value"]
        apple = spawn_apple()
        ate = True

    # ---------- BONUS APPLE COLLISION ----------
    if bonus:
        bx, by = bonus["pos"]
        bsize = bonus["size"]

        if bx <= new_head[0] < bx + bsize and by <= new_head[1] < by + bsize:
            score += bonus["value"]
            bonus = None
            ate = True

    if not ate:
        snake.pop()

    # ---------- BONUS SPAWN ----------
    if bonus is None and random.random() < 0.02:  # small chance each frame
        bonus = spawn_bonus()

    # ---------- BONUS TIMER ----------
    if bonus:
        bonus["time"] -= 1
        if bonus["time"] <= 0:
            bonus = None

    # ---------- DRAW ----------
    SCREEN.fill(BLACK)

    # Snake
    for segment in snake:
        pygame.draw.rect(SCREEN, GREEN, (*segment, CELL_SIZE, CELL_SIZE))

    # Normal apple
    ax, ay = apple["pos"]
    size = apple["size"]
    pygame.draw.rect(SCREEN, RED, (ax, ay, size, size))

    text = font.render(str(apple["value"]), True, WHITE)
    SCREEN.blit(text, text.get_rect(center=(ax + size // 2, ay + size // 2)))

    # Bonus apple
    if bonus:
        bx, by = bonus["pos"]
        bsize = bonus["size"]

        pygame.draw.rect(SCREEN, YELLOW, (bx, by, bsize, bsize))

        seconds = bonus["time"] // FPS  # convert frames → seconds
        text = font.render(str(seconds), True, BLACK)
        SCREEN.blit(text, text.get_rect(center=(bx + bsize // 2, by + bsize // 2)))

    # Score
    score_text = font.render("Score: " + str(score), True, WHITE)
    SCREEN.blit(score_text, (10, 10))

    pygame.display.update()
    clock.tick(FPS)