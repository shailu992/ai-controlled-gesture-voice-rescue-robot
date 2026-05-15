
import pygame
import sys
import subprocess


# Initialize Pygame
pygame.init()

# Screen dimensions
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
sw, sh = screen.get_size()


pygame.display.set_caption("Gesture Mode Instructions")

# Colors
DARK_BLUE = (7, 10, 25)
CYAN = (0, 255, 255)
BLACK = (0, 0, 0)
BUTTON_COLOR =CYAN  # neon cyan outer glow

# Fonts
heading_font = pygame.font.SysFont(None, 48)
text_font = pygame.font.SysFont(None, 28)
button_font = pygame.font.SysFont(None, 28)

# Gesture instructions with corresponding images
instructions = [
    ("FORWARD --> Index Finger(Robot moves forward)","images/forward.png"),
    ("BACKWARD --> Fist(Robot moves backward)","images/backward.png"),
    ("STOP --> Palm(Robot Stops)","images/stop.png"),
    ("LEFT --> Index pointing left(Robot moves to left)","images/left.png "),
    ("RIGHT --> Index pointing right(Robot moves to right)","images/right.png")
]

# Button class with glow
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
                             self.rect.inflate(i*8, i*8), border_radius=10)
        # Draw button
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10)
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



def instruction_page():
    # Load images
    gesture_images = {}
    for name, filename in instructions:
        gesture_images[name] = pygame.image.load(filename).convert_alpha()
        gesture_images[name] = pygame.transform.scale(gesture_images[name], (40, 40))  # scale icons

    running = True
    while running:
        screen.fill(DARK_BLUE)

        # Container Dimensions
        container_width, container_height = 600, 350
        container_x = sw // 2 - container_width // 2
        container_y = sh // 2 - container_height // 2 - 50

        # Draw heading above container
        heading_text = "Gesture Mode Instructions"
        heading_surface = heading_font.render(heading_text, True, CYAN)
        heading_rect = heading_surface.get_rect(center=(sw//2, container_y - 40))
        screen.blit(heading_surface, heading_rect)

        # Draw container
        container_rect = pygame.Rect(container_x, container_y, container_width, container_height)
        pygame.draw.rect(screen, CYAN, container_rect, border_radius=10)
        pygame.draw.rect(screen, BLACK, container_rect, 3, border_radius=10)  # border

        # Draw instructions with icons
        y_offset = container_y + 20
        for name, _ in instructions:
            # Draw icon
            screen.blit(gesture_images[name], (container_x + 20, y_offset))
            # Draw text next to icon
            text_surface = text_font.render(name, True, BLACK)
            screen.blit(text_surface, (container_x + 80, y_offset + 8))
            y_offset += 60

        # Draw button
        
        get_started_button.draw(screen)
        back_button.draw(screen)


        for event in pygame.event.get():

            if get_started_button.is_clicked(event):
                pygame.quit()          # close instructions
                import gesture_game    # 🔥 start your game
                sys.exit()
            if back_button.is_clicked(event):
                pygame.quit()
                subprocess.run(["python", "main1.py", "--menu"])
                sys.exit()




        pygame.display.flip()

# Run instruction page
instruction_page()
pygame.quit()
    