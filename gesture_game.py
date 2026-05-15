import pygame, sys, random
import cv2
import mediapipe as mp

pygame.init()
pygame.mixer.init()

# ------------------------------
# Setup Pygame
# ------------------------------
WIDTH, HEIGHT = 900, 600
HUD_HEIGHT = 160
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Robot Rescue Mission")

# --- Music ---
try:
    pygame.mixer.music.load("sounds/gamebg_music.mp3")
    pygame.mixer.music.play(-1)
except:
    print("⚠️ Could not load music")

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

# ------------------------------
# Game objects
# ------------------------------
robot_x, robot_y = WIDTH//2, HEIGHT//2 - HUD_HEIGHT
robot_speed = 5

def random_spawn(size=(50,50)):
    while True:
        x = random.randint(50, WIDTH-size[0]-50)
        y = random.randint(50, HEIGHT-size[1]-HUD_HEIGHT-10)
        return x, y

humans = [{"x": random_spawn((40,40))[0],
           "y": random_spawn((40,40))[1],
           "rescued": False,
           "delivered": False} for _ in range(random.randint(2, 3))]

obstacles = [{"x": random_spawn((50,50))[0],
              "y": random_spawn((50,50))[1]} for _ in range(6)]

flag_x, flag_y = random_spawn((60,60))

carrying_human = None
rescued_count = 0
font = pygame.font.SysFont(None, 40)
message = ""
clock = pygame.time.Clock()

# ------------------------------
# POPUP STATE (NEW)
# ------------------------------
show_popup = False
popup_handled = False
ai_message_active = False


# ------------------------------
# Gesture Detection Setup
# ------------------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1,
                       min_detection_confidence=0.7,
                       min_tracking_confidence=0.7)
cap = cv2.VideoCapture(0)

last_gesture = "Stop"
gesture_timer = 0
GESTURE_HOLD_FRAMES = 10

def detect_gesture(landmarks):
    index_up = landmarks[8].y < landmarks[6].y
    middle_up = landmarks[12].y < landmarks[10].y
    ring_up = landmarks[16].y < landmarks[14].y
    pinky_up = landmarks[20].y < landmarks[18].y
    fingers = [index_up, middle_up, ring_up, pinky_up]

    index_tip = landmarks[8]
    index_base = landmarks[5]
    dx = index_tip.x - index_base.x
    dy = index_tip.y - index_base.y

    if all(fingers): return "Stop"
    if dy < -0.05: return "Forward"
    if dy > 0.05: return "Backward"
    if dx < -0.05: return "Left"
    if dx > 0.05: return "Right"
    return "Stop"

def get_gesture():
    global last_gesture, gesture_timer
    success, frame = cap.read()
    if not success:
        return last_gesture, frame

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    gesture = None
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            gesture = detect_gesture(hand_landmarks.landmark)

    if gesture:
        last_gesture = gesture
        gesture_timer = GESTURE_HOLD_FRAMES
    else:
        if gesture_timer > 0:
            gesture_timer -= 1
        else:
            last_gesture = "Stop"

    frame = cv2.resize(frame, (220, 150))
    return last_gesture, frame

# ------------------------------
# Draw functions
# ------------------------------
def draw(hud_frame):
    if background:
        screen.blit(background, (0, 0))
    else:
        screen.fill((40, 40, 40))

    if flag_img: screen.blit(flag_img, (flag_x, flag_y))
    if robot_img: screen.blit(robot_img, (robot_x, robot_y))

    for h in humans:
        if not h["rescued"] and human_img:
            screen.blit(human_img, (h["x"], h["y"]))

    for obs in obstacles:
        if obstacle_img:
            screen.blit(obstacle_img, (obs["x"], obs["y"]))

    if message:
        screen.blit(font.render(message, True, (255,255,0)), (20,20))

    score = font.render(f"Delivered: {rescued_count}/{len(humans)}", True, (0,255,0))
    screen.blit(score, (20,60))

    pygame.draw.rect(screen, (30,30,30), (0, HEIGHT-HUD_HEIGHT, WIDTH, HUD_HEIGHT))

    if hud_frame is not None:
        hud_surface = pygame.surfarray.make_surface(cv2.cvtColor(hud_frame, cv2.COLOR_BGR2RGB))
        hud_surface = pygame.transform.rotate(hud_surface, -90)
        hud_surface = pygame.transform.flip(hud_surface, True, False)
        screen.blit(hud_surface, (WIDTH-240, HEIGHT-HUD_HEIGHT+5))

def draw_popup():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0,0,0,160))
    screen.blit(overlay, (0,0))

    box = pygame.Rect(WIDTH//2-220, HEIGHT//2-120, 440, 220)
    pygame.draw.rect(screen, (245,245,245), box, border_radius=15)
    pygame.draw.rect(screen, (0,150,0), box, 4, border_radius=15)

    title = pygame.font.SysFont(None, 46).render("Mission Complete!", True, (0,120,0))
    msg = pygame.font.SysFont(None, 30).render("All humans rescued successfully", True, (0,0,0))

    screen.blit(title, title.get_rect(center=(WIDTH//2, HEIGHT//2-45)))
    screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2-5)))

    exit_btn = pygame.Rect(WIDTH//2-60, HEIGHT//2+40, 120, 45)
    pygame.draw.rect(screen, (200,0,0), exit_btn, border_radius=10)

    exit_txt = pygame.font.SysFont(None, 30).render("EXIT", True, (255,255,255))
    screen.blit(exit_txt, exit_txt.get_rect(center=exit_btn.center))

    return exit_btn

# ------------------------------
# Main Loop
# ------------------------------
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release(); cv2.destroyAllWindows()
            pygame.quit(); sys.exit()

        if show_popup and event.type == pygame.MOUSEBUTTONDOWN:
            if exit_button.collidepoint(event.pos):
                cap.release(); cv2.destroyAllWindows()
                pygame.quit(); sys.exit()

    gesture, hud_frame = get_gesture()

    if not show_popup:
        dx = dy = 0
        if gesture == "Left": dx = -robot_speed
        elif gesture == "Right": dx = robot_speed
        elif gesture == "Forward": dy = -robot_speed
        elif gesture == "Backward": dy = robot_speed

        next_x = max(0, min(WIDTH-50, robot_x+dx))
        next_y = max(0, min(HEIGHT-HUD_HEIGHT-50, robot_y+dy))

        robot_rect = pygame.Rect(next_x, next_y, 50, 50)
        blocked = any(robot_rect.colliderect(pygame.Rect(o["x"], o["y"], 50, 50)) for o in obstacles)

        if not blocked:
            robot_x, robot_y = next_x, next_y
        else:
            # AI tries alternate directions
            alternatives = [
                (-robot_speed, 0),
                (robot_speed, 0),
                (0, -robot_speed),
                (0, robot_speed)
            ]

            moved = False
            for ax, ay in alternatives:
                tx = max(0, min(WIDTH-50, robot_x + ax))
                ty = max(0, min(HEIGHT-HUD_HEIGHT-50, robot_y + ay))

                test_rect = pygame.Rect(tx, ty, 50, 50)
                if not any(test_rect.colliderect(pygame.Rect(o["x"], o["y"], 50, 50)) for o in obstacles):
                    robot_x, robot_y = tx, ty
                    message = "🤖 AI changed direction to avoid obstacle"
                    ai_message_active = True
                    moved = True
                    break

            if not moved:
                message = "🚫 AI stopped – no safe path"
                ai_message_active = True


        robot_rect = pygame.Rect(robot_x, robot_y, 50, 50)

        if carrying_human is None:
            for h in humans:
                if not h["rescued"] and robot_rect.colliderect(pygame.Rect(h["x"], h["y"], 40, 40)):
                    carrying_human = h
                    h["rescued"] = True
                    if not ai_message_active:
                        message = "Human rescued! Take to safe zone"
                    break

        if carrying_human and robot_rect.colliderect(pygame.Rect(flag_x, flag_y, 60, 60)):
            if not carrying_human["delivered"]:
                carrying_human["delivered"] = True
                rescued_count += 1
            carrying_human = None

        if rescued_count == len(humans) and not popup_handled:
            show_popup = True
            popup_handled = True

    draw(hud_frame)
    ai_message_active = False


    if show_popup:
        exit_button = draw_popup()

    pygame.display.flip()
    clock.tick(30)
