# game2.py
import pygame, sys, random, threading, queue, time, difflib
import speech_recognition as sr

pygame.init()
pygame.mixer.init()

# Screen setup
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Robot Rescue Mission")

# --- Music ---
try:
    pygame.mixer.music.load("sounds/gamebg_music.mp3")
    pygame.mixer.music.play(-1)  # loop forever
except:
    print("⚠️ Could not load music")

# Load images safely
def load_image(name, size=None):
    try:
        img = pygame.image.load(name)
        if size:
            img = pygame.transform.scale(img, size)
        return img
    except:
        print(f"⚠️ Could not load {name}, using placeholder.")
        return None

background = load_image("images/map.png", (WIDTH, HEIGHT))
robot_img = load_image("images/robot.png", (50, 50))
human_img = load_image("images/human.png", (40, 40))
flag_img = load_image("images/safezone.png", (60, 60))
obstacle_img = load_image("images/obstacle.png", (50, 50))

# Robot
robot_x, robot_y = WIDTH//2, HEIGHT//2
robot_speed = 0.7          # 🔽 slower speed for smoother movement
current_cmd = None         # current direction from voice

# Humans & obstacles
humans = [{"x": random.randint(50, WIDTH-90),
           "y": random.randint(50, HEIGHT-90),
           "rescued": False,
           "delivered": False} for _ in range(random.randint(2, 3))]

obstacles = [{"x": random.randint(50, WIDTH-90),
              "y": random.randint(50, HEIGHT-90)} for _ in range(6)]

flag_x, flag_y = random.randint(100, WIDTH-100), random.randint(100, HEIGHT-100)

# State
carrying_human = None
rescued_count = 0
font = pygame.font.SysFont(None, 40)
message = ""
clock = pygame.time.Clock()


# ------------------------------
# Mission Complete Popup State
# ------------------------------
show_popup = False
popup_handled = False   # prevents blinking

# --- Speech setup (STABLE) ---
r = sr.Recognizer()
r.dynamic_energy_threshold = True
r.energy_threshold = 120
r.pause_threshold = 0.8
r.non_speaking_duration = 0.4


command_queue = queue.Queue()

COMMANDS = {
    "forward": ["forward", "move forward", "go forward"],
    "backward": ["backward", "move backward", "go back"],
    "left": ["left", "turn left", "go left","move left"],
    "right": ["right", "turn right", "go right","move right"],
    "stop": ["stop", "halt", "pause"],
    "exit": ["exit", "quit"]
}



import difflib
def map_text_to_cmd(text):
    t = text.lower().strip()
    print("🔎 Processing:", t)

    # -------------------------
    # Common mis-hear fixes
    # -------------------------
    replacements = {
        "write": "right",
        "rite": "right",
        "rihgt": "right",
        "light": "right",
        "bright": "right",

        "lift": "left",
        "let": "left",
        "lef": "left",
        "into": "left",
        "in to": "left",
        "l e f t": "left",

        "format": "forward",
        "for word": "forward",
        "foreword": "forward",

        "back word": "backward",
        "back ward": "backward",
    }

    for k, v in replacements.items():
        t = t.replace(k, v)

    # -------------------------
    # Direct phrase match
    # -------------------------
    for cmd, keywords in COMMANDS.items():
        for k in keywords:
            if k in t:
                return cmd

    # -------------------------
    # Fuzzy word match
    # -------------------------
    words = t.split()
    for word in words:
        for cmd, keywords in COMMANDS.items():
            for k in keywords:
                match = difflib.get_close_matches(word, keywords, n=1, cutoff=0.5)
                if match:
                    return cmd

    return None




def listen_commands():
    with sr.Microphone() as source:
        print("🎤 Calibrating mic...")
        r.adjust_for_ambient_noise(source, duration=1)
        print("✅ Ready!")

    while True:
        try:
            with sr.Microphone() as source:
                print("🎙 Speak...")
                audio = r.listen(source, timeout=5, phrase_time_limit=3)

            text = r.recognize_google(audio)
            print("📢 Heard:", text)
            print("📝 RAW TEXT:", text)

            cmd = map_text_to_cmd(text)
            if cmd:
                print("✅ Command:", cmd)
                command_queue.put(cmd)

        except sr.UnknownValueError:
            print("❌ Didn't catch that")
        except sr.WaitTimeoutError:
            pass
        except Exception as e:
            print("⚠ Speech error:", e)


threading.Thread(target=listen_commands, daemon=True).start()


# --- Drawing ---
def draw():
    if background:
        screen.blit(background, (0, 0))
    else:
        screen.fill((50, 50, 50))

    if flag_img:
        screen.blit(flag_img, (flag_x, flag_y))

    if robot_img:
        screen.blit(robot_img, (robot_x, robot_y))

    for h in humans:
        if not h["rescued"] and human_img:
            screen.blit(human_img, (h["x"], h["y"]))

    for obs in obstacles:
        if obstacle_img:
            screen.blit(obstacle_img, (obs["x"], obs["y"]))

    if message:
        text = font.render(message, True, (255, 255, 0))
        screen.blit(text, (20, 20))

    score_text = font.render(f"Delivered: {rescued_count}/{len(humans)}", True, (0, 255, 0))
    screen.blit(score_text, (20, 60))


def draw_popup():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(WIDTH//2 - 220, HEIGHT//2 - 120, 440, 220)
    pygame.draw.rect(screen, (245, 245, 245), box, border_radius=15)
    pygame.draw.rect(screen, (0, 150, 0), box, 4, border_radius=15)

    title = pygame.font.SysFont(None, 46).render(
        "Mission Complete!", True, (0, 120, 0)
    )
    msg = pygame.font.SysFont(None, 30).render(
        "All humans rescued successfully", True, (0, 0, 0)
    )

    screen.blit(title, title.get_rect(center=(WIDTH//2, HEIGHT//2 - 45)))
    screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 - 5)))

    exit_btn = pygame.Rect(WIDTH//2 - 60, HEIGHT//2 + 40, 120, 45)
    pygame.draw.rect(screen, (200, 0, 0), exit_btn, border_radius=10)

    exit_txt = pygame.font.SysFont(None, 30).render("EXIT", True, (255, 255, 255))
    screen.blit(exit_txt, exit_txt.get_rect(center=exit_btn.center))

    return exit_btn

def ai_move_with_avoidance(robot_x, robot_y, cmd, obstacles):
    # Step size
    step = robot_speed

    # Preferred direction (user command)
    directions = {
        "left": [(-step, 0), (0, -step), (0, step)],
        "right": [(step, 0), (0, -step), (0, step)],
        "forward": [(0, -step), (-step, 0), (step, 0)],
        "backward": [(0, step), (-step, 0), (step, 0)]
    }

    if cmd not in directions:
        return robot_x, robot_y, False

    # Try main + alternative directions
    for dx, dy in directions[cmd]:
        nx = robot_x + dx
        ny = robot_y + dy

        # Bounds
        nx = max(0, min(WIDTH-50, nx))
        ny = max(0, min(HEIGHT-50, ny))

        test_rect = pygame.Rect(nx, ny, 50, 50)

        blocked = any(
            test_rect.colliderect(pygame.Rect(o["x"], o["y"], 50, 50))
            for o in obstacles
        )

        if not blocked:
            return nx, ny, True   # AI found safe move

    # No safe path
    return robot_x, robot_y, False


# --- Main Loop ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()

        if show_popup and event.type == pygame.MOUSEBUTTONDOWN:
            if exit_button.collidepoint(event.pos):
                pygame.quit(); sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                current_cmd = "forward"
                message = "Keyboard: forward"
            elif event.key == pygame.K_DOWN:
                current_cmd = "backward"
                message = "Keyboard: backward"
            elif event.key == pygame.K_LEFT:
                current_cmd = "left"
                message = "Keyboard: left"
            elif event.key == pygame.K_RIGHT:
                current_cmd = "right"
                message = "Keyboard: right"
            elif event.key == pygame.K_SPACE:
                current_cmd = None
                message = "Stopped (keyboard)"

    # ----------------------------
    # Handle new voice commands
    # ----------------------------
    if not command_queue.empty():
        cmd = command_queue.get()

        if cmd == "stop":
            current_cmd = None
            message = "Stopped."

        elif cmd == "exit":
            pygame.quit()
            sys.exit()

        else:
            current_cmd = cmd
            message = f"Command: {current_cmd}"

    # ----------------------------
    # Continuous movement
    # ----------------------------
    if not show_popup:
        dx, dy = 0, 0
        if current_cmd == "left": dx = -robot_speed
        elif current_cmd == "right": dx = robot_speed
        elif current_cmd == "forward": dy = -robot_speed
        elif current_cmd == "backward": dy = robot_speed

        next_x = robot_x + dx
        next_y = robot_y + dy

        # Screen bounds
        next_x = max(0, min(WIDTH-50, next_x))
        next_y = max(0, min(HEIGHT-50, next_y))

        # Obstacle check
        # ----------------------------
        # AI Obstacle Avoidance
        # ----------------------------
        if current_cmd:
            new_x, new_y, moved = ai_move_with_avoidance(
                robot_x, robot_y, current_cmd, obstacles
            )

            if moved:
                robot_x, robot_y = new_x, new_y
            else:
                message = "🚫 AI stopped – no safe path"


        # ----------------------------
        # Human rescue
        # ----------------------------
        if carrying_human is None:
            for h in humans:
                if not h["rescued"]:
                    if pygame.Rect(robot_x, robot_y, 50, 50).colliderect(
                        pygame.Rect(h["x"], h["y"], 40, 40)
                    ):
                        carrying_human = h
                        h["rescued"] = True
                        message = "Human rescued! Take to flag."
                        break

        # ----------------------------
        # Deliver human
        # ----------------------------
        flag_rect = pygame.Rect(flag_x, flag_y, 60, 60)
        if carrying_human and pygame.Rect(robot_x, robot_y, 50, 50).colliderect(flag_rect):
            if not carrying_human["delivered"]:
                carrying_human["delivered"] = True
                rescued_count += 1
                message = f"Human delivered! ({rescued_count}/{len(humans)})"
            carrying_human = None

        # ----------------------------
        # Win condition
        # ----------------------------
        if rescued_count == len(humans) and not popup_handled:
            message = "🎉 All humans rescued! Mission Complete!"
            show_popup = True
            popup_handled = True

    # ----------------------------
    # Drawing
    # ----------------------------
    draw()
    if show_popup:
        exit_button = draw_popup()

    pygame.display.flip()
    clock.tick(30)     