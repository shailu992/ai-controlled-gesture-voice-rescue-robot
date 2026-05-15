import pygame
import sys
import subprocess
from sound_manager import play_click, play_loading

# Initialize
pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Select Your Rescue Mission Level")
clock = pygame.time.Clock()

play_loading()  # Play loading sound after screen setup

# Colors
DARK = (20, 20, 25)
WHITE = (255, 255, 255)
CYAN = (0, 255, 247)
ORANGE = (255, 180, 0)
RED = (255, 80, 80)

# Fonts
font_title = pygame.font.SysFont("arial", 60, bold=True)
font_button = pygame.font.SysFont("arial", 40)

# Glowing button function
def draw_glowing_button(rect, label, color):
    mouse_pos = pygame.mouse.get_pos()
    is_hovered = rect.collidepoint(mouse_pos)
    glow_intensity = 100 if is_hovered else 60

    glow_surface = pygame.Surface((rect.width + 20, rect.height + 20), pygame.SRCALPHA)
    pygame.draw.rect(glow_surface, (*color, glow_intensity), glow_surface.get_rect(), border_radius=24)
    screen.blit(glow_surface, (rect.x - 10, rect.y - 10))

    pygame.draw.rect(screen, color, rect, border_radius=12)
    text = font_button.render(label, True, WHITE)
    screen.blit(text, (rect.centerx - text.get_width() // 2, rect.centery - 20))

# Button positions
sw, sh = screen.get_width(), screen.get_height()
easy_rect = pygame.Rect(sw // 2 - 150, sh // 2 - 120, 300, 60)
medium_rect = pygame.Rect(sw // 2 - 150, sh // 2, 300, 60)
hard_rect = pygame.Rect(sw // 2 - 150, sh // 2 + 120, 300, 60)

# Main loop
while True:
    screen.fill(DARK)

    # Title
    title = font_title.render("Select Your Rescue Mission Level", True, WHITE)
    screen.blit(title, (sw // 2 - title.get_width() // 2, 100))

    # Draw buttons
    draw_glowing_button(easy_rect, "Easy Level", CYAN)
    draw_glowing_button(medium_rect, "Medium Level", ORANGE)
    draw_glowing_button(hard_rect, "Hard Level", RED)

    # Event handling
    mouse_pos = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if easy_rect.collidepoint(mouse_pos):
                play_click()
                pygame.quit()
                subprocess.run(["python", "gesture_game.py"])
                sys.exit()
            elif medium_rect.collidepoint(mouse_pos):
                play_click()
                pygame.quit()
                subprocess.run(["python", "medium_level.py"])
                sys.exit()
            elif hard_rect.collidepoint(mouse_pos):
                play_click()
                pygame.quit()
                subprocess.run(["python", "hard_level.py"])
                sys.exit()

    pygame.display.update()
    clock.tick(60)
