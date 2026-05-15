import pygame
import sys
import subprocess

# Initialize Pygame
pygame.init()

# Fullscreen mode
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
sw, sh = screen.get_size()

pygame.display.set_caption("Voice Mode Instructions")

# Colors
DARK_BLUE = (7, 10, 25)
CYAN = (0, 255, 255)
BLACK = (0, 0, 0)
BUTTON_COLOR = CYAN   # neon cyan glow

# Fonts
heading_font = pygame.font.SysFont(None, 48)
text_font = pygame.font.SysFont(None, 28)
button_font = pygame.font.SysFont(None, 28)

# Voice instructions with corresponding images
voice_commands = [
    ("SAY FORWARD(Robot moves forward)", "images/mic.png"),
    ("SAY BACKWARD(Robot moves backward)", "images/mic.png"),
    ("SAY LEFT(Robot moves left)", "images/mic.png"),
    ("SAY RIGHT(Robot moves right)", "images/mic.png"),
    ("SAY STOP(Robot stop)", "images/mic.png")
]

# Button class with glow (same as gesture page)
class Button:
    def __init__(self, x, y, width, height, text, color, glow_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.glow_color = glow_color

    def draw(self, screen):
        # Draw glow
        for i in range(4, 0, -1):
            pygame.draw.rect(screen, self.glow_color,
                             self.rect.inflate(i*12, i*12), border_radius=15)
        # Draw button
        pygame.draw.rect(screen, self.color, self.rect, border_radius=15)
        # Draw text
        text_surface = button_font.render(self.text, True, BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

# Create Get Started button

get_started_button = Button(
    sw//2 - 260, sh//2 + 200,
    220, 50,
    "Get Started",
    CYAN,
    BUTTON_COLOR
)

# Create Back button
back_button = Button(
    sw //2+ 50, sh//2 + 200,                 
    220, 50,                                         
    "Back",
    CYAN,
    BUTTON_COLOR
)



def voice_instruction_page():
    # Load icons
    command_images = {}
    for name, filename in voice_commands:
        command_images[name] = pygame.image.load(filename).convert_alpha()
        command_images[name] = pygame.transform.scale(command_images[name], (40, 40))  # scale icon

    running = True
    while running:
        screen.fill(DARK_BLUE)

        # Container dimensions
        container_width, container_height = 600 , 350
        container_x = sw // 2 - container_width // 2
        container_y = sh // 2 - container_height // 2 - 50

        # Draw heading
        heading_text = "Voice Mode Instructions"
        heading_surface = heading_font.render(heading_text, True, CYAN)
        heading_rect = heading_surface.get_rect(center=(sw//2, container_y - 40))
        screen.blit(heading_surface, heading_rect)

        # Draw container
        container_rect = pygame.Rect(container_x, container_y, container_width, container_height)
        pygame.draw.rect(screen, CYAN, container_rect, border_radius=20)
        pygame.draw.rect(screen, BLACK, container_rect, 3, border_radius=20)  # border

        # Draw voice commands with icons
        y_offset = container_y + 20
        for name, _ in voice_commands:
            screen.blit(command_images[name], (container_x + 20, y_offset))
            text_surface = text_font.render(name, True, BLACK)
            screen.blit(text_surface, (container_x + 80, y_offset + 8))
            y_offset += 60

        # Draw button
        get_started_button.draw(screen)
        back_button.draw(screen)

        for event in pygame.event.get():

            if get_started_button.is_clicked(event):
                pygame.quit()          # close instruction window
                import speech_game     # 🔥 start the game
                sys.exit()
            if back_button.is_clicked(event):
                pygame.quit()
                subprocess.run(["python", "main1.py", "--menu"])
                sys.exit()


        pygame.display.flip()

# Run voice instruction page
voice_instruction_page()
pygame.quit()
