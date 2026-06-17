import pygame
import sys
import random
import math
from collections import deque

# Initialize Pygame
pygame.init()
pygame.joystick.init()

# Screen setup
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
fullscreen = False
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("My First 2D Game - Maze Rounds")

# Clock and fonts
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 28)
large_font = pygame.font.Font(None, 64)

# Colors
WHITE = (255, 255, 255)
BLUE = (0, 128, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
GRAY = (150, 150, 150)
DARK_GRAY = (50, 50, 50)
YELLOW = (255, 215, 0)

# Gameplay constants
PLAYER_SIZE = 32
PLAYER_SPEED = 9
BORDER_SIZE = 24
MAX_ROUNDS = 50
ROUND_TIME_SECONDS = 300
ENEMY_SIZE = 32
BULLET_SIZE = 6
BULLET_SPEED = 12
MAZE_COLS = 14
MAZE_ROWS = 11
CELL_SIZE = 50
MAZE_MARGIN = 44
WALL_THICKNESS = 16
ROUND_COMPLETE_DELAY = 2.0
MAZE_WIDTH = MAZE_COLS * CELL_SIZE
MAZE_HEIGHT = MAZE_ROWS * CELL_SIZE
MAZE_START_X = (SCREEN_WIDTH - MAZE_WIDTH) // 2
MAZE_START_Y = (SCREEN_HEIGHT - MAZE_HEIGHT) // 2

# Control state
joystick = None
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()

# Game state
MENU = "menu"
PLAY = "play"
GAME_OVER = "game_over"
state = MENU
selected_menu_index = 0
selected_round = 1
score = 0
round_time_left = ROUND_TIME_SECONDS
round_complete = False
message_text = ""
enemies_killed_this_round = 0
max_enemies_per_round = 20

# Trigger state
trigger_values = {'lt': 0.0, 'rt': 0.0}
laser_active = False
laser_time_left = 0.0
LASER_DURATION = 5.0
rt_fire_timer = 0.0
RT_FIRE_RATE = 0.12

# Player and objects
player_rect = pygame.Rect(BORDER_SIZE + 10, SCREEN_HEIGHT - BORDER_SIZE - PLAYER_SIZE - 10, PLAYER_SIZE, PLAYER_SIZE)
enemies = []
bullets = []
maze_walls = []


def clamp_rect_to_border(rect):
    rect.left = max(rect.left, BORDER_SIZE)
    rect.right = min(rect.right, SCREEN_WIDTH - BORDER_SIZE)
    rect.top = max(rect.top, BORDER_SIZE)
    rect.bottom = min(rect.bottom, SCREEN_HEIGHT - BORDER_SIZE)


def create_maze(round_number):
    # Maze disabled per user request — return empty wall list
    return []


def get_border_spawn_position():
    edge = random.choice(['top', 'bottom', 'left', 'right'])
    if edge == 'top':
        x = random.randint(BORDER_SIZE + 10, SCREEN_WIDTH - BORDER_SIZE - ENEMY_SIZE - 10)
        y = BORDER_SIZE + 10
    elif edge == 'bottom':
        x = random.randint(BORDER_SIZE + 10, SCREEN_WIDTH - BORDER_SIZE - ENEMY_SIZE - 10)
        y = SCREEN_HEIGHT - BORDER_SIZE - ENEMY_SIZE - 10
    elif edge == 'left':
        x = BORDER_SIZE + 10
        y = random.randint(BORDER_SIZE + 10, SCREEN_HEIGHT - BORDER_SIZE - ENEMY_SIZE - 10)
    else:
        x = SCREEN_WIDTH - BORDER_SIZE - ENEMY_SIZE - 10
        y = random.randint(BORDER_SIZE + 10, SCREEN_HEIGHT - BORDER_SIZE - ENEMY_SIZE - 10)
    return x, y


def create_enemies(round_number):
    enemies_list = []
    # Spawn a fixed 20 enemies as requested
    count = 20
    for i in range(count):
        x, y = get_border_spawn_position()
        speed = 1.8 + round_number * 0.03 + random.random() * 1.0
        enemies_list.append({'rect': pygame.Rect(x, y, ENEMY_SIZE, ENEMY_SIZE), 'speed': speed, 'dir_x': random.choice([-1, 1]), 'dir_y': random.choice([-1, 1])})
    return enemies_list


def spawn_new_enemy(round_number):
    """Spawn a single new enemy"""
    x, y = get_border_spawn_position()
    speed = 1.8 + round_number * 0.03 + random.random() * 1.0
    return {'rect': pygame.Rect(x, y, ENEMY_SIZE, ENEMY_SIZE), 'speed': speed, 'dir_x': random.choice([-1, 1]), 'dir_y': random.choice([-1, 1])}


def reset_round():
    global player_rect, enemies, bullets, maze_walls, score, round_time_left, round_complete, message_text, enemies_killed_this_round, laser_active, laser_time_left, rt_fire_timer
    player_rect = pygame.Rect(SCREEN_WIDTH // 2 - PLAYER_SIZE // 2, SCREEN_HEIGHT // 2 - PLAYER_SIZE // 2, PLAYER_SIZE, PLAYER_SIZE)
    bullets = []
    maze_walls = []
    enemies = create_enemies(selected_round)
    round_time_left = ROUND_TIME_SECONDS
    round_complete = False
    message_text = ""
    enemies_killed_this_round = 0
    laser_active = False
    laser_time_left = 0.0
    rt_fire_timer = 0.0


def move_rect(rect, dx, dy, walls):
    rect.x += dx
    for wall in walls:
        if rect.colliderect(wall):
            if dx > 0:
                rect.right = wall.left
            elif dx < 0:
                rect.left = wall.right
    rect.y += dy
    for wall in walls:
        if rect.colliderect(wall):
            if dy > 0:
                rect.bottom = wall.top
            elif dy < 0:
                rect.top = wall.bottom
    clamp_rect_to_border(rect)
    return rect


def draw_menu():
    screen.fill(BLUE)
    title = large_font.render("MAZE ROUNDS", True, YELLOW)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))

    options = ["Start Game", f"Select Round: {selected_round}", "Exit"]
    for index, option in enumerate(options):
        color = WHITE if index != selected_menu_index else GREEN
        text = font.render(option, True, color)
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 220 + index * 70))

    info = small_font.render("Use arrow keys or left stick to move menu. Press Enter to confirm.", True, WHITE)
    screen.blit(info, (SCREEN_WIDTH // 2 - info.get_width() // 2, 520))
    rounds_info = small_font.render(f"Available rounds: 1 - {MAX_ROUNDS}", True, WHITE)
    screen.blit(rounds_info, (SCREEN_WIDTH // 2 - rounds_info.get_width() // 2, 560))


def draw_game():
    screen.fill(GREEN)
    pygame.draw.rect(screen, BLACK, (0, 0, SCREEN_WIDTH, BORDER_SIZE))
    pygame.draw.rect(screen, BLACK, (0, SCREEN_HEIGHT - BORDER_SIZE, SCREEN_WIDTH, BORDER_SIZE))
    pygame.draw.rect(screen, BLACK, (0, 0, BORDER_SIZE, SCREEN_HEIGHT))
    pygame.draw.rect(screen, BLACK, (SCREEN_WIDTH - BORDER_SIZE, 0, BORDER_SIZE, SCREEN_HEIGHT))

    for bullet in bullets:
        pygame.draw.circle(screen, BLACK, (int(bullet['x']), int(bullet['y'])), BULLET_SIZE)

    for enemy in enemies:
        pygame.draw.circle(screen, RED, (enemy['rect'].centerx, enemy['rect'].centery), ENEMY_SIZE // 2)
        pygame.draw.circle(screen, DARK_GRAY, (enemy['rect'].centerx, enemy['rect'].centery), ENEMY_SIZE // 2, 3)
        enemy_text = small_font.render("Z", True, WHITE)
        screen.blit(enemy_text, (enemy['rect'].centerx - enemy_text.get_width() // 2, enemy['rect'].centery - enemy_text.get_height() // 2))

    pygame.draw.rect(screen, BLUE, player_rect, 0)
    pygame.draw.rect(screen, DARK_GRAY, player_rect, 3)
    soldier_text = font.render("S", True, YELLOW)
    screen.blit(soldier_text, (player_rect.centerx - soldier_text.get_width() // 2, player_rect.centery - soldier_text.get_height() // 2))

    if laser_active:
        pygame.draw.line(screen, YELLOW, (player_rect.centerx, 0), (player_rect.centerx, player_rect.centery - 4), 8)
        pygame.draw.line(screen, YELLOW, (player_rect.centerx, SCREEN_HEIGHT), (player_rect.centerx, player_rect.centery + 4), 8)
        pygame.draw.line(screen, YELLOW, (0, player_rect.centery), (player_rect.centerx - 4, player_rect.centery), 8)
        pygame.draw.line(screen, YELLOW, (SCREEN_WIDTH, player_rect.centery), (player_rect.centerx + 4, player_rect.centery), 8)

    score_text = font.render(f"Round {selected_round}   Score: {score}", True, BLACK)
    screen.blit(score_text, (30, 10))
    kills_text = font.render(f"Enemies Killed: {enemies_killed_this_round}/{max_enemies_per_round}", True, BLACK)
    screen.blit(kills_text, (30, 45))
    timer_text = font.render(f"Time: {int(round_time_left // 60):02d}:{int(round_time_left % 60):02d}", True, BLACK)
    screen.blit(timer_text, (SCREEN_WIDTH - timer_text.get_width() - 30, 10))
    control_text = small_font.render("Arrow keys or left stick to move. SPACE to shoot. LT=laser beam, RT=continuous fire. F11=Fullscreen", True, BLACK)
    screen.blit(control_text, (30, SCREEN_HEIGHT - 40))

    if round_complete or state == GAME_OVER:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        end_text = large_font.render(message_text, True, YELLOW)
        screen.blit(end_text, (SCREEN_WIDTH // 2 - end_text.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        hint_text = font.render("Press Enter or Start to return to menu.", True, WHITE)
        screen.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, SCREEN_HEIGHT // 2 + 40))


def get_controller_move():
    dx = 0
    dy = 0
    if joystick is None:
        return dx, dy

    # Left stick axes: axis 0 = left/right, axis 1 = up/down
    axis_x = joystick.get_axis(0)
    axis_y = joystick.get_axis(1)
    dead_zone = 0.3
    if abs(axis_x) > dead_zone:
        dx = int(axis_x * PLAYER_SPEED)
    if abs(axis_y) > dead_zone:
        dy = int(axis_y * PLAYER_SPEED)
    return dx, dy


def toggle_fullscreen():
    """Toggle between fullscreen and windowed mode"""
    global screen, fullscreen
    fullscreen = not fullscreen
    if fullscreen:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("My First 2D Game - Maze Rounds")


def vibrate(low_freq=0.5, high_freq=0.5, duration=100):
    """Trigger controller vibration (rumble)"""
    if joystick is not None:
        try:
            joystick.rumble(low_freq, high_freq, duration)
        except:
            pass  # Vibration not supported


def fire_bullets():
    center_x = player_rect.centerx
    center_y = player_rect.centery
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    for dir_x, dir_y in directions:
        bullets.append({'x': center_x, 'y': center_y, 'dir_x': dir_x, 'dir_y': dir_y})
    
    # Vibrate controller when shooting
    vibrate(low_freq=0.3, high_freq=0.3, duration=50)


def update_enemies():
    for enemy in enemies:
        # Chase the player
        dx = player_rect.centerx - enemy['rect'].centerx
        dy = player_rect.centery - enemy['rect'].centery
        
        # Normalize direction
        dist = math.sqrt(dx**2 + dy**2)
        if dist > 0:
            dx /= dist
            dy /= dist
        
        # Move towards player with maze collisions
        move_rect(enemy['rect'], int(dx * enemy['speed']), 0, maze_walls)
        move_rect(enemy['rect'], 0, int(dy * enemy['speed']), maze_walls)


def update_bullets():
    for bullet in bullets[:]:
        bullet['x'] += bullet['dir_x'] * BULLET_SPEED
        bullet['y'] += bullet['dir_y'] * BULLET_SPEED

        bullet_rect = pygame.Rect(int(bullet['x'] - BULLET_SIZE), int(bullet['y'] - BULLET_SIZE), BULLET_SIZE * 2, BULLET_SIZE * 2)
        for wall in maze_walls:
            if bullet_rect.colliderect(wall):
                if bullet in bullets:
                    bullets.remove(bullet)
                break

        if bullet not in bullets:
            continue

        if (bullet['x'] < BORDER_SIZE or bullet['x'] > SCREEN_WIDTH - BORDER_SIZE or
                bullet['y'] < BORDER_SIZE or bullet['y'] > SCREEN_HEIGHT - BORDER_SIZE):
            if bullet in bullets:
                bullets.remove(bullet)


def check_collisions():
    global score, round_complete, state, message_text, enemies_killed_this_round
    for enemy in enemies[:]:
        if player_rect.colliderect(enemy['rect']):
            state = GAME_OVER
            message_text = f"Game Over! Score: {score}"
            # Vibrate controller when hit
            vibrate(low_freq=1.0, high_freq=1.0, duration=300)
            return

    for bullet in bullets[:]:
        bullet_rect = pygame.Rect(int(bullet['x']) - BULLET_SIZE, int(bullet['y']) - BULLET_SIZE, BULLET_SIZE * 2, BULLET_SIZE * 2)
        for enemy in enemies[:]:
            if bullet_rect.colliderect(enemy['rect']):
                if bullet in bullets:
                    bullets.remove(bullet)
                if enemy in enemies:
                    enemies.remove(enemy)
                    enemies_killed_this_round += 1
                    score += 10
                    # Vibrate controller when killing enemy
                    vibrate(low_freq=0.7, high_freq=0.7, duration=150)
                    if enemies_killed_this_round < max_enemies_per_round:
                        enemies.append(spawn_new_enemy(selected_round))
                    elif not enemies:
                        round_complete = True
                        state = GAME_OVER
                        message_text = "Congrats!"
                break

    if laser_active:
        laser_rects = [
            pygame.Rect(player_rect.centerx - 4, 0, 8, player_rect.centery),
            pygame.Rect(player_rect.centerx - 4, player_rect.centery, 8, SCREEN_HEIGHT - player_rect.centery),
            pygame.Rect(0, player_rect.centery - 4, player_rect.centerx, 8),
            pygame.Rect(player_rect.centerx, player_rect.centery - 4, SCREEN_WIDTH - player_rect.centerx, 8)
        ]
        for enemy in enemies[:]:
            if any(laser_rect.colliderect(enemy['rect']) for laser_rect in laser_rects):
                enemies.remove(enemy)
                enemies_killed_this_round += 1
                score += 10
                vibrate(low_freq=0.7, high_freq=0.7, duration=150)
                if enemies_killed_this_round < max_enemies_per_round:
                    enemies.append(spawn_new_enemy(selected_round))
                elif not enemies:
                    round_complete = True
                    state = GAME_OVER
                    message_text = "Congrats!"


def process_menu_input(event):
    global selected_menu_index, selected_round, state
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_DOWN:
            selected_menu_index = (selected_menu_index + 1) % 3
        elif event.key == pygame.K_UP:
            selected_menu_index = (selected_menu_index - 1) % 3
        elif event.key == pygame.K_LEFT and selected_menu_index == 1:
            selected_round = max(1, selected_round - 1)
        elif event.key == pygame.K_RIGHT and selected_menu_index == 1:
            selected_round = min(MAX_ROUNDS, selected_round + 1)
        elif event.key == pygame.K_RETURN:
            if selected_menu_index == 0:
                start_game()
            elif selected_menu_index == 2:
                pygame.quit()
                sys.exit()
    elif event.type == pygame.JOYHATMOTION:
        hat_x, hat_y = event.value
        if hat_y == -1:
            selected_menu_index = (selected_menu_index + 1) % 3
        elif hat_y == 1:
            selected_menu_index = (selected_menu_index - 1) % 3
        if selected_menu_index == 1:
            if hat_x == -1:
                selected_round = max(1, selected_round - 1)
            elif hat_x == 1:
                selected_round = min(MAX_ROUNDS, selected_round + 1)
    elif event.type == pygame.JOYBUTTONDOWN:
        if event.button == 7:
            if selected_menu_index == 0:
                start_game()
            elif selected_menu_index == 2:
                pygame.quit()
                sys.exit()


def process_play_input(event):
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_SPACE:
            fire_bullets()
        elif event.key == pygame.K_ESCAPE:
            return_to_menu()
    elif event.type == pygame.JOYBUTTONDOWN:
        if event.button == 7:
            return_to_menu()
    elif event.type == pygame.JOYAXISMOTION:
        if joystick is not None:
            if event.axis in (2, 4):
                trigger_values['lt'] = event.value
            elif event.axis in (5, 3):
                trigger_values['rt'] = event.value


def process_game_over_input(event):
    if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
        return_to_menu()
    elif event.type == pygame.JOYBUTTONDOWN and event.button == 7:
        return_to_menu()


def start_game():
    global state, score, round_time_left
    state = PLAY
    score = 0
    round_time_left = ROUND_TIME_SECONDS
    reset_round()


def return_to_menu():
    global state, selected_menu_index
    state = MENU
    selected_menu_index = 0


# Start in menu
reset_round()

while True:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        # Toggle fullscreen with F11
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            toggle_fullscreen()

        if state == MENU:
            process_menu_input(event)
        elif state == PLAY:
            process_play_input(event)
        else:
            process_game_over_input(event)

    if state == MENU:
        draw_menu()
    elif state == PLAY:
        move_dx = 0
        move_dy = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            move_dx -= PLAYER_SPEED
        if keys[pygame.K_RIGHT]:
            move_dx += PLAYER_SPEED
        if keys[pygame.K_UP]:
            move_dy -= PLAYER_SPEED
        if keys[pygame.K_DOWN]:
            move_dy += PLAYER_SPEED

        stick_dx, stick_dy = get_controller_move()
        if stick_dx or stick_dy:
            move_dx = stick_dx
            move_dy = stick_dy

        move_rect(player_rect, move_dx, 0, maze_walls)
        move_rect(player_rect, 0, move_dy, maze_walls)

        # Trigger-based shooting controls
        if trigger_values['lt'] > 0.5 and not laser_active:
            laser_active = True
            laser_time_left = LASER_DURATION
        if trigger_values['rt'] > 0.5:
            rt_fire_timer -= dt
            if rt_fire_timer <= 0:
                fire_bullets()
                rt_fire_timer = RT_FIRE_RATE
        else:
            rt_fire_timer = 0.0

        if laser_active:
            laser_time_left -= dt
            if laser_time_left <= 0:
                laser_active = False
                laser_time_left = 0.0

        update_enemies()
        update_bullets()
        check_collisions()

        round_time_left -= dt
        if round_time_left <= 0 and state == PLAY:
            state = GAME_OVER
            message_text = "Time Up Baby!"

        draw_game()
    else:
        draw_game()

    pygame.display.flip()

# this is my game