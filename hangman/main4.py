import sys
import os
import random
import pygame
from datetime import datetime

# ------------------ Check arguments ------------------
if len(sys.argv) < 2:
    print("Error: missing argument (need a wordlist file)")
    sys.exit(1)

filename = sys.argv[1]
if not os.path.exists(filename):
    print(f"Error: file '{filename}' not found")
    sys.exit(1)

with open(filename, "r") as f:
    words = [line.strip().lower() for line in f if line.strip().isalpha()]

if not words:
    print("Error: no valid words found in file")
    sys.exit(1)

# ------------------ Game setup ------------------
WIDTH, HEIGHT = 600, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (173, 216, 230)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hangman")
clock = pygame.time.Clock()

MAX_WRONG = 6
record_file = "best_scores.txt"

def pick_word():
    return random.choice(words)

def draw_stickman_progress(surface, wrong):
    if wrong > 0:  # base
        pygame.draw.line(surface, BLACK, (100, 500), (200, 500), 3)
    if wrong > 1:  # pole
        pygame.draw.line(surface, BLACK, (150, 500), (150, 150), 3)
    if wrong > 2:  # top
        pygame.draw.line(surface, BLACK, (150, 150), (300, 150), 3)
    if wrong > 3:  # rope
        pygame.draw.line(surface, BLACK, (300, 150), (300, 200), 3)
    if wrong > 4:  # head
        pygame.draw.circle(surface, BLACK, (300, 230), 30, 3)
    if wrong > 5:  # body
        pygame.draw.line(surface, BLACK, (300, 260), (300, 360), 3)

def start_new_round():
    return pick_word(), set(), set(), 0, False, False

def mask_word(secret, guessed):
    return " ".join(c if c in guessed else "_" for c in secret)

# ------------------ Best score handling ------------------
def get_best_attempts():
    if os.path.exists(record_file):
        with open(record_file, "r") as f:
            lines = f.readlines()
            if lines:
                try:
                    return int(lines[-1].split()[-2])  
                except:
                    return None
    return None

def save_best_attempts(word, attempts):
    date = datetime.today().isoformat()
    with open(record_file, "a") as f:
        f.write(f"{date} {word} {attempts} attempts\n")

# ------------------ Start game ------------------
secret, guessed, wrong_set, wrong_count, won, lost = start_new_round()
best_attempts = get_best_attempts()
attempts = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.unicode.isalpha() and len(event.unicode) == 1 and not (won or lost):
                letter = event.unicode.lower()
                attempts += 1
                if letter in secret:
                    guessed.add(letter)
                else:
                    if letter not in wrong_set:
                        wrong_set.add(letter)
                        wrong_count += 1

    # --- check win/lose ---
    if all(c in guessed for c in secret):
        won = True
    elif wrong_count >= MAX_WRONG:
        lost = True

    # --- Drawing ---
    screen.fill(BLUE)

    # Masked word
    masked = mask_word(secret, guessed)
    font = pygame.font.SysFont(None, 60)
    text = font.render(masked, True, BLACK)
    screen.blit(text, (200, 450))

    # Wrong letters
    wrong_txt = "Wrong: " + " ".join(sorted(wrong_set)).upper()
    font_small = pygame.font.SysFont(None, 30)
    wrong_text = font_small.render(wrong_txt, True, BLACK)
    screen.blit(wrong_text, (50, 500))

    # Attempts left
    left_txt = f"Attempts left: {MAX_WRONG - wrong_count}"
    left_text = font_small.render(left_txt, True, BLACK)
    screen.blit(left_text, (400, 500))

    # Draw hangman progress
    draw_stickman_progress(screen, wrong_count)

    # Win/lose messages
    if won:
        if best_attempts is None or attempts < best_attempts:
            save_best_attempts(secret, attempts)
            msg = f'Best ever!!! You\'ve guessed "{secret}" in {attempts} attempts.'
        else:
            msg = f'You\'ve guessed "{secret}" in {attempts} attempts. The record is {best_attempts} attempts.'
        win_text = font.render(msg, True, BLACK)
        screen.blit(win_text, (50, 300))

    elif lost:
        lose_text = font.render(f"YOU LOST! Word was '{secret}'", True, BLACK)
        screen.blit(lose_text, (50, 300))

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
