import pygame
import sys
import time
import subprocess
start_direct_menu = "--menu" in sys.argv


# --------------------------------
# INIT
# --------------------------------
pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Rescue Mission Map")
clock = pygame.time.Clock()

# --------------------------------
# SOUNDS
# --------------------------------
click_sound = pygame.mixer.Sound("sounds/button-click.mp3")
loading_sound = pygame.mixer.Sound("sounds/loading-sweep.mp3")

# --------------------------------
# COLORS
# --------------------------------
DARK = (20, 20, 25)
WHITE = (255, 255, 255)
CYAN = (0, 255, 247)
BLACK = (0, 0, 0)

# --------------------------------
# FONTS
# --------------------------------
font_title = pygame.font.SysFont("arial", 48, bold=True)
font_label = pygame.font.SysFont("arial", 40)
font_hint = pygame.font.SysFont("arial", 28)
font_percent = pygame.font.SysFont("arial", 36)

# --------------------------------
# LOADING SCREEN
# --------------------------------
def draw_loading_boxes(progress):
    screen.fill(DARK)

    box_count = 5
    spacing = 100
    box_size = 60
    start_x = screen.get_width() // 2 - (box_count * spacing) // 2
    y = screen.get_height() // 2 - 50

    for i in range(box_count):
        color = CYAN if i < int(progress * box_count) else WHITE
        pygame.draw.rect(
            screen, color,
            (start_x + i * spacing, y, box_size, box_size),
            border_radius=10
        )

    percent = font_percent.render(f"{int(progress * 100)}%", True, WHITE)
    label = font_hint.render("Loading...", True, WHITE)

    screen.blit(percent, (screen.get_width()//2 - percent.get_width()//2, y + 100))
    screen.blit(label, (screen.get_width()//2 - label.get_width()//2, y + 140))

    pygame.display.update()

# play loading animation
if not start_direct_menu:
    loading_sound.play()
    start = time.time()
    while time.time() - start < 5:
        draw_loading_boxes((time.time() - start) / 5)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        clock.tick(60)


# --------------------------------
# INTRO IMAGE
# --------------------------------
def draw_intro(image):
    screen.fill((7, 10, 25))
    img = pygame.transform.scale(image, screen.get_size())
    screen.blit(img, (0, 0))
    pygame.display.update()

intro_image = pygame.image.load("images/intro_image.jpeg")

if not start_direct_menu:
    start = time.time()
    while time.time() - start < 4:
        draw_intro(intro_image)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        clock.tick(60)


# --------------------------------
# BUTTON DRAW
# --------------------------------
def draw_button(rect, text):
    pygame.draw.rect(screen, CYAN, rect, border_radius=12)
    label = font_label.render(text, True, BLACK)
    screen.blit(label, label.get_rect(center=rect.center))

# --------------------------------
# MAIN MENU
# --------------------------------
def draw_menu():
    screen.fill((7, 10, 25))
    sw, sh = screen.get_size()

    title = font_title.render("RESCUE MISSION MAP", True, WHITE)
    screen.blit(title, (sw//2 - title.get_width()//2, 80))

    global gesture_btn, voice_btn, exit_btn

    gesture_btn = pygame.Rect(sw//2 - 260, sh//2 - 40, 220, 70)
    voice_btn   = pygame.Rect(sw//2 + 40,  sh//2 - 40, 220, 70)
    exit_btn    = pygame.Rect(sw//2 - 110, sh//2 + 100, 220, 70)

    draw_button(gesture_btn, "Gesture Mode")
    draw_button(voice_btn, "Voice Mode")
    draw_button(exit_btn, "Exit")

    pygame.display.update()

# --------------------------------
# MAIN LOOP
# --------------------------------
while True:
    draw_menu()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if gesture_btn.collidepoint(event.pos):
                click_sound.play()
                pygame.quit()
                subprocess.run(["python", "gesture_instructions.py"])
                sys.exit()

            elif voice_btn.collidepoint(event.pos):
                click_sound.play()
                pygame.quit()
                subprocess.run(["python", "voice_instructions.py"])
                sys.exit()

            elif exit_btn.collidepoint(event.pos):
                click_sound.play()
                pygame.quit()
                sys.exit()

    clock.tick(60)
