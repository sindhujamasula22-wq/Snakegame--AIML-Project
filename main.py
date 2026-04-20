import pygame
import random
import sys
import math
import numpy as np
import os
import datetime

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 900, 650
BLOCK = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SnakeRush LEGENDARY EDITION")
clock = pygame.time.Clock()

# ---------------- COLORS ----------------
BLACK = (10, 10, 20)
PURPLE1 = (30, 0, 60)
PURPLE2 = (80, 0, 120)
WHITE = (240, 240, 240)
NEON_GREEN = (0, 255, 180)
NEON_RED = (255, 60, 60)
NEON_BLUE = (0, 200, 255)

# ---------------- FONTS ----------------
title_font = pygame.font.SysFont("arial", 80, bold=True)
menu_font = pygame.font.SysFont("arial", 40)
small_font = pygame.font.SysFont("arial", 25)

# ---------------- SOUND ----------------
def generate_beep(freq, duration):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = np.zeros((n_samples, 2), dtype=np.int16)
    for s in range(n_samples):
        t = float(s)/sample_rate
        wave = 32767 * math.sin(2 * math.pi * freq * t)
        buf[s][0] = int(wave)
        buf[s][1] = int(wave)
    return pygame.sndarray.make_sound(buf)

eat_sound = generate_beep(900, 0.08)
gameover_sound = generate_beep(200, 0.4)

LEADERBOARD_FILE = "leaderboard.txt"
LOGIN_FILE = "login_history.txt"

# ---------------- PARTICLES ----------------
particles = []

def update_particles():
    if len(particles) < 120:
        particles.append([random.randint(0, WIDTH),
                          random.randint(0, HEIGHT),
                          random.uniform(-0.7, 0.7),
                          random.uniform(-0.7, 0.7)])

    for p in particles:
        p[0] += p[2]
        p[1] += p[3]
        pygame.draw.circle(screen, NEON_BLUE, (int(p[0]), int(p[1])), 2)

        if p[0] < 0 or p[0] > WIDTH:
            p[2] *= -1
        if p[1] < 0 or p[1] > HEIGHT:
            p[3] *= -1

# ---------------- BACKGROUND ----------------
def draw_gradient():
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(PURPLE1[0] + (PURPLE2[0]-PURPLE1[0]) * ratio)
        b = int(PURPLE1[2] + (PURPLE2[2]-PURPLE1[2]) * ratio)
        pygame.draw.line(screen, (r, 0, b), (0, y), (WIDTH, y))

# ---------------- NEON DRAW ----------------
def draw_neon(color, rect):
    for i in range(6, 0, -1):
        glow = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.rect(screen, glow,
                         (rect[0]-i, rect[1]-i,
                          rect[2]+i*2, rect[3]+i*2),
                         border_radius=6)
    pygame.draw.rect(screen, color, rect, border_radius=6)

# ---------------- GAME OVER CARD ----------------
def game_over_card(player_name, score):
    while True:
        clock.tick(60)
        draw_gradient()
        update_particles()

        title = title_font.render("GAME OVER", True, NEON_RED)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 150))

        score_text = menu_font.render(f"{player_name} | Score: {score}", True, NEON_GREEN)
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 300))

        hint = small_font.render("Press ENTER to Continue", True, WHITE)
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 500))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return

# ---------------- TITLE INTRO ----------------
def title_intro():
    angle = 0
    while True:
        clock.tick(60)
        draw_gradient()
        update_particles()

        title = title_font.render("SnakeRush", True, WHITE)
        subtitle = menu_font.render("LEGENDARY EDITION", True, NEON_GREEN)

        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 200))

        for i in range(25):
            x = 150 + i * 25
            y = 420 + math.sin(angle + i * 0.4) * 30
            shade = 150 + i * 4
            color = (0, min(shade,255), 150)
            draw_neon(color, (x, y, BLOCK, BLOCK))

        angle += 0.08

        start_text = small_font.render("Press ENTER to continue", True, WHITE)
        screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, 550))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return

# ---------------- LOGIN SCREEN ----------------
def login_screen():
    name = ""
    email = ""
    active = "name"

    while True:
        clock.tick(60)
        draw_gradient()
        update_particles()

        title = title_font.render("Login", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))

        name_text = menu_font.render("Name: " + name, True, NEON_GREEN)
        email_text = menu_font.render("Email: " + email, True, NEON_BLUE)

        screen.blit(name_text, (200, 250))
        screen.blit(email_text, (200, 320))

        hint = small_font.render("TAB to switch | ENTER to continue", True, WHITE)
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 500))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    active = "email" if active == "name" else "name"
                elif event.key == pygame.K_RETURN:
                    if name and email:
                        with open(LOGIN_FILE, "a") as f:
                            f.write(f"{name},{email},{datetime.datetime.now()}\n")
                        return name
                elif event.key == pygame.K_BACKSPACE:
                    if active == "name":
                        name = name[:-1]
                    else:
                        email = email[:-1]
                else:
                    if active == "name":
                        name += event.unicode
                    else:
                        email += event.unicode

# ---------------- LEADERBOARD ----------------
def leaderboard_screen():
    while True:
        clock.tick(60)
        draw_gradient()
        update_particles()

        title = title_font.render("Leaderboard", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))

        scores = []
        if os.path.exists(LEADERBOARD_FILE):
            with open(LEADERBOARD_FILE, "r") as f:
                for line in f:
                    parts = line.strip().split(",")
                    if len(parts) == 2:
                        scores.append((parts[0], int(parts[1])))

        scores.sort(key=lambda x: x[1], reverse=True)

        y = 220
        for name, score in scores[:5]:
            text = menu_font.render(f"{name} - {score}", True, NEON_GREEN)
            screen.blit(text, (WIDTH//2 - text.get_width()//2, y))
            y += 60

        hint = small_font.render("Press ENTER to Restart", True, WHITE)
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 550))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return

# ---------------- GAME LOOP ----------------
def game_loop(player_name):
    snake = [(200, 200)]
    direction = (BLOCK, 0)
    food = (random.randrange(0, WIDTH, BLOCK),
            random.randrange(0, HEIGHT, BLOCK))

    score = 0
    speed = 10
    boss = False

    while True:
        clock.tick(speed)

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    direction = (0, -BLOCK)
                if event.key == pygame.K_DOWN:
                    direction = (0, BLOCK)
                if event.key == pygame.K_LEFT:
                    direction = (-BLOCK, 0)
                if event.key == pygame.K_RIGHT:
                    direction = (BLOCK, 0)

        head = (snake[0][0] + direction[0],
                snake[0][1] + direction[1])

        if (head in snake or
            head[0] < 0 or head[0] >= WIDTH or
            head[1] < 0 or head[1] >= HEIGHT):

            gameover_sound.play()
            with open(LEADERBOARD_FILE, "a") as f:
                f.write(f"{player_name},{score}\n")

            game_over_card(player_name, score)
            return score

        snake.insert(0, head)

        if head == food:
            eat_sound.play()
            score += 1
            speed += 0.3
            food = (random.randrange(0, WIDTH, BLOCK),
                    random.randrange(0, HEIGHT, BLOCK))
        else:
            snake.pop()

        if score >= 12:
            boss = True

        draw_gradient()
        update_particles()

        color = NEON_RED if boss else NEON_GREEN
        for segment in snake:
            draw_neon(color, (*segment, BLOCK, BLOCK))

        pulse = abs(math.sin(pygame.time.get_ticks()*0.005))
        food_color = (255, int(120 + 135*pulse), int(120 + 135*pulse))
        draw_neon(food_color, (*food, BLOCK, BLOCK))

        score_text = small_font.render(f"{player_name} | Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        pygame.display.update()

# ---------------- MAIN ----------------
def main():
    while True:
        title_intro()
        player = login_screen()
        game_loop(player)
        leaderboard_screen()

main()