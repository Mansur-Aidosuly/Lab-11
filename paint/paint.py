import pygame
import sys
import math

pygame.init()

# ================= SCREEN =================
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint with Hotbar")

clock = pygame.time.Clock()
FPS = 120

# ================= SETTINGS =================
drawing = False
mode = "pen"
color = "blue"
radius = 3

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# canvas background
screen.fill(WHITE)

font = pygame.font.SysFont("Arial", 18)

# ================= BUTTON CLASS =================
class Button:
    def __init__(self, x, y, w, h, text, value, bg):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.value = value
        self.bg = bg

    def draw(self, surf, font, active=False):
        # draw button background
        pygame.draw.rect(surf, self.bg, self.rect)

        # border (red if active)
        border_color = (255, 0, 0) if active else (0, 0, 0)
        pygame.draw.rect(surf, border_color, self.rect, 2)

        # draw text (if exists)
        if self.text:
            label = font.render(self.text, True, BLACK)
            surf.blit(label, (self.rect.x + 5, self.rect.y + 5))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

# ================= DRAW FUNCTIONS =================
def draw_line(surf, start, end, color, width):
    pygame.draw.line(surf, pygame.Color(color), start, end, width)

def draw_rect(surf, start, end, color, width):
    rect = pygame.Rect(min(start[0], end[0]),
                       min(start[1], end[1]),
                       abs(end[0] - start[0]),
                       abs(end[1] - start[1]))
    pygame.draw.rect(surf, pygame.Color(color), rect, width)

def draw_circle(surf, start, end, color, width):
    center = ((start[0] + end[0]) // 2, (start[1] + end[1]) // 2)
    r = max(abs(end[0] - start[0]), abs(end[1] - start[1])) // 2
    pygame.draw.circle(surf, pygame.Color(color), center, r, width)

def draw_square(surf, start, end, color, width):
    side = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
    rect = pygame.Rect(start[0], start[1], side, side)
    pygame.draw.rect(surf, pygame.Color(color), rect, width)

def draw_right_triangle(surf, start, end, color, width):
    points = [(start[0], start[1]), (start[0], end[1]), (end[0], end[1])]
    pygame.draw.polygon(surf, pygame.Color(color), points, width)

def draw_equilateral_triangle(surf, start, end, color, width):
    side = abs(end[0] - start[0])
    height = int((math.sqrt(3) / 2) * side)

    p1 = (start[0], start[1])
    p2 = (start[0] + side, start[1])
    p3 = (start[0] + side // 2, start[1] - height)

    pygame.draw.polygon(surf, pygame.Color(color), [p1, p2, p3], width)

def draw_rhombus(surf, start, end, color, width):
    center = ((start[0] + end[0]) // 2, (start[1] + end[1]) // 2)
    points = [
        (center[0], start[1]),
        (end[0], center[1]),
        (center[0], end[1]),
        (start[0], center[1])
    ]
    pygame.draw.polygon(surf, pygame.Color(color), points, width)

# ================= HOTBAR =================
tool_buttons = [
    Button(10, 60, 80, 30, "Pen", "pen", (200,200,200)),
    Button(100, 60, 80, 30, "Erase", "erase", (200,200,200)),
    Button(190, 60, 80, 30, "Rect", "rect", (200,200,200)),
    Button(280, 60, 80, 30, "Circle", "circle", (200,200,200)),
    Button(370, 60, 80, 30, "Square", "square", (200,200,200)),
    Button(460, 60, 110, 30, "Tri R", "triangle_right", (200,200,200)),
    Button(580, 60, 110, 30, "Tri EQ", "triangle_eq", (200,200,200)),
    Button(700, 60, 90, 30, "Rhombus", "rhombus", (200,200,200)),
]

color_buttons = [
    Button(10, 100, 40, 30, "", "black", (0,0,0)),
    Button(60, 100, 40, 30, "", "red", (255,0,0)),
    Button(110, 100, 40, 30, "", "green", (0,255,0)),
    Button(160, 100, 40, 30, "", "blue", (0,0,255)),
    Button(210, 100, 40, 30, "", "yellow", (255,255,0)),
]

# ================= VARIABLES =================
start_pos = (0, 0)
last_pos = (0, 0)

# ================= MAIN LOOP =================
while True:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        # ================= MOUSE =================
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos

            clicked_ui = False

            # check tool buttons
            for b in tool_buttons:
                if b.is_clicked(pos):
                    mode = b.value
                    clicked_ui = True

            # check color buttons
            for b in color_buttons:
                if b.is_clicked(pos):
                    color = b.value
                    clicked_ui = True

            # ONLY start drawing if not UI
            if not clicked_ui and pos[1] > 140:
                drawing = True
                start_pos = pos
                last_pos = pos

        if event.type == pygame.MOUSEBUTTONUP:
            if not drawing:
                continue  # ignore UI clicks

            drawing = False

            if mode == "rect":
                draw_rect(screen, start_pos, event.pos, color, radius)
            elif mode == "circle":
                draw_circle(screen, start_pos, event.pos, color, radius)
            elif mode == "square":
                draw_square(screen, start_pos, event.pos, color, radius)
            elif mode == "triangle_right":
                draw_right_triangle(screen, start_pos, event.pos, color, radius)
            elif mode == "triangle_eq":
                draw_equilateral_triangle(screen, start_pos, event.pos, color, radius)
            elif mode == "rhombus":
                draw_rhombus(screen, start_pos, event.pos, color, radius)

        if event.type == pygame.MOUSEMOTION and drawing:
            if mode == "pen":
                draw_line(screen, last_pos, event.pos, color, radius)
            elif mode == "erase":
                draw_line(screen, last_pos, event.pos, WHITE, radius)

            last_pos = event.pos

        # ================= KEYBOARD =================
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                screen.fill(WHITE)

            if event.key == pygame.K_UP:
                radius += 1
            if event.key == pygame.K_DOWN and radius > 1:
                radius -= 1

    # ================= DRAW UI =================
    pygame.draw.rect(screen, (220,220,220), (0, 0, WIDTH, 140))

    # draw buttons
    for b in tool_buttons:
        b.draw(screen, font, active=(mode == b.value))

    for b in color_buttons:
        b.draw(screen, font, active=(color == b.value))

    # info text
    info = font.render(f"Mode: {mode} | Color: {color} | Size: {radius}", True, BLACK)
    screen.blit(info, (10, 10))

    pygame.display.update()
    clock.tick(FPS)