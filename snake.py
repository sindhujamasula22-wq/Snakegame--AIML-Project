import pygame
import random
import os
import sys
import math

pygame.init()

# ================= SETTINGS =================
WIDTH, HEIGHT = 600, 600
BLOCK = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SnakeRush - Neon Arcade Edition")

clock = pygame.time.Clock()

# Colors
BLACK = (10, 10, 10)
NEON_GREEN = (0, 255, 120)
NEON_HEAD = (0, 255, 200)
RED = (255, 60, 60)
WHITE = (255, 255, 255)
BLUE = (0, 150, 255)
PURPLE = (180, 0, 255)

font_small = pygame.font.SysFont("Arial", 20)
font_big = pygame.font.SysFont("Arial", 40)

leaderboard_file = "leaderboard.txt"

# ================= LOAD ANIME IMAGES =================
def load_anime_images():
    try:
        left = pygame.image.load("anime_left.png").convert_alpha()
        right = pygame.image.load("anime_right.png").convert_alpha()

        left = pygame.transform.scale(left, (200, 300))
        right = pygame.transform.scale(right, (200, 300))

        return left, right
    except:
        return None, None

anime_left, anime_right = load_anime_images()

# ================= GRADIENT BACKGROUND =================
def draw_gradient():
    for y in range(HEIGHT):
        r = int(50 + 100 * math.sin(y * 0.01))
        g = int(50 + 100 * math.sin(y * 0.015))
        b = int(100 + 100 * math.sin(y * 0.02))
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

# ================= GLOW EFFECT =================
def draw_glow(surface, color, pos, radius):
    glow_surface = pygame.Surface((radius*4, radius*4), pygame.SRCALPHA)
    pygame.draw.circle(glow_surface, (*color, 50), (radius*2, radius*2), radius*2)
    surface.blit(glow_surface, (pos[0]-radius*2, pos[1]-radius*2))

# ================= INTRO SCREEN =================
def intro_screen():
    pulse = 0
    title_font = pygame.font.SysFont("Arial", 75, bold=True)
    subtitle_font = pygame.font.SysFont("Arial", 25)

    while True:
        draw_gradient()

        pulse += 0.05
        glow_intensity = int(200 + 55 * math.sin(pulse))

        title_color = (0, glow_intensity, 150)

        title_surface = title_font.render("SnakeRush", True, title_color)
        subtitle_surface = subtitle_font.render("Neon Arcade Edition", True, WHITE)
        continue_surface = subtitle_font.render("Press Any Key To Start", True, WHITE)

        screen.blit(title_surface, (WIDTH//2 - title_surface.get_width()//2, 150))
        screen.blit(subtitle_surface, (WIDTH//2 - subtitle_surface.get_width()//2, 230))
        screen.blit(continue_surface, (WIDTH//2 - continue_surface.get_width()//2, 500))

        # Draw anime images if available
        if anime_left:
            screen.blit(anime_left, (0, 250))
        if anime_right:
            screen.blit(anime_right, (WIDTH-200, 250))

        pygame.display.update()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                return

# ================= BACKGROUND =================
def draw_background():
    screen.fill(BLACK)

# ================= LEADERBOARD =================
def save_score(name, score):
    scores = load_scores()
    scores.append((name, score))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)[:5]
    with open(leaderboard_file, "w") as f:
        for n, s in scores:
            f.write(f"{n},{s}\n")

def load_scores():
    if not os.path.exists(leaderboard_file):
        return []
    scores = []
    with open(leaderboard_file, "r") as f:
        for line in f:
            n, s = line.strip().split(",")
            scores.append((n, int(s)))
    return scores

# ================= TEXT =================
def draw_text(text, font, color, x, y):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))

# ================= PLAYER NAME =================
def get_player_name():
    name = ""
    while True:
        draw_background()
        draw_text("ENTER YOUR NAME:", font_big, WHITE, 150, 200)
        draw_text(name, font_big, NEON_GREEN, 250, 260)
        draw_text("Press ENTER to Continue", font_small, WHITE, 180, 320)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return name if name else "Player"
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                else:
                    if len(name) < 10:
                        name += event.unicode

# ================= DIFFICULTY =================
def select_difficulty():
    while True:
        draw_background()
        draw_text("SELECT DIFFICULTY", font_big, NEON_GREEN, 140, 150)
        draw_text("1 - Easy", font_small, WHITE, 250, 250)
        draw_text("2 - Medium", font_small, WHITE, 250, 290)
        draw_text("3 - Hard", font_small, WHITE, 250, 330)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return 8
                if event.key == pygame.K_2:
                    return 12
                if event.key == pygame.K_3:
                    return 18

# ================= SNAKE =================
def draw_snake(snake, direction):
    for i, segment in enumerate(snake):
        x, y = segment
        center = (x+BLOCK//2, y+BLOCK//2)

        draw_glow(screen, NEON_GREEN, center, BLOCK//2)

        color = NEON_HEAD if i == len(snake)-1 else NEON_GREEN
        pygame.draw.circle(screen, color, center, BLOCK//2)

# ================= FOOD =================
def draw_food(position):
    x, y = position
    center = (x+BLOCK//2, y+BLOCK//2)
    draw_glow(screen, RED, center, BLOCK//2)
    pygame.draw.circle(screen, RED, center, BLOCK//2)

# ================= GAME LOOP =================
def game_loop(player_name, speed):
    snake = [(WIDTH//2, HEIGHT//2)]
    direction = (BLOCK, 0)
    food = (random.randrange(0, WIDTH, BLOCK),
            random.randrange(0, HEIGHT, BLOCK))
    score = 0

    while True:
        clock.tick(speed)
        draw_background()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and direction != (BLOCK, 0):
                    direction = (-BLOCK, 0)
                if event.key == pygame.K_RIGHT and direction != (-BLOCK, 0):
                    direction = (BLOCK, 0)
                if event.key == pygame.K_UP and direction != (0, BLOCK):
                    direction = (0, -BLOCK)
                if event.key == pygame.K_DOWN and direction != (0, -BLOCK):
                    direction = (0, BLOCK)

        head_x, head_y = snake[-1]
        new_head = (head_x + direction[0], head_y + direction[1])

        if (new_head in snake or
            new_head[0] < 0 or new_head[0] >= WIDTH or
            new_head[1] < 0 or new_head[1] >= HEIGHT):
            save_score(player_name, score)
            return

        snake.append(new_head)

        if new_head == food:
            score += 10
            food = (random.randrange(0, WIDTH, BLOCK),
                    random.randrange(0, HEIGHT, BLOCK))
        else:
            snake.pop(0)

        draw_food(food)
        draw_snake(snake, direction)
        draw_text(f"{player_name} : {score}", font_small, WHITE, 10, 10)

        pygame.display.update()

# ================= MAIN =================
def main():
    intro_screen()
    player_name = get_player_name()
    speed = select_difficulty()

    while True:
        game_loop(player_name, speed)

main()
