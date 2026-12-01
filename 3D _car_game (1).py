import pygame
import random
import sys

pygame.init()

# Screen settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Highway Racer - Python")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)
small_font = pygame.font.SysFont("Arial", 22)

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GREEN = (40, 150, 40)
GRAY = (90, 90, 90)
RED = (220, 40, 40)
BLUE = (40, 100, 230)
YELLOW = (255, 220, 0)

# Game settings
player_width = 48
player_height = 85
player_x = WIDTH // 2
player_y = HEIGHT - 120
player_speed = 7

traffic = []
score = 0
game_speed = 5
game_over = False


def road_width(y):
    """Returns road width based on perspective."""
    factor = (y / HEIGHT)
    return 180 + factor * 440


def road_left(y):
    """Returns left edge of the road."""
    return WIDTH // 2 - road_width(y) // 2


def draw_road():
    screen.fill(GREEN)

    # Road shape
    road_points = [
        (WIDTH // 2 - 90, 0),
        (WIDTH // 2 + 90, 0),
        (WIDTH // 2 + 310, HEIGHT),
        (WIDTH // 2 - 310, HEIGHT)
    ]

    pygame.draw.polygon(screen, GRAY, road_points)

    # Road borders
    pygame.draw.line(screen, WHITE, road_points[0], road_points[3], 5)
    pygame.draw.line(screen, WHITE, road_points[1], road_points[2], 5)

    # Moving lane markings
    for i in range(12):
        y = (i * 65 + score * 5) % HEIGHT
        width = road_width(y)
        center = WIDTH // 2

        # Perspective scaling
        mark_width = max(2, int(5 + y / 100))
        mark_height = max(5, int(20 + y / 20))

        for lane in [-1, 1]:
            x = center + lane * width / 6
            pygame.draw.rect(
                screen,
                WHITE,
                (x - mark_width // 2, y, mark_width, mark_height)
            )


def draw_player():
    # Player car body
    pygame.draw.rect(
        screen, BLUE,
        (player_x - player_width // 2,
         player_y,
         player_width,
         player_height),
        border_radius=8
    )

    # Windshield
    pygame.draw.rect(
        screen, (120, 220, 255),
        (player_x - 15, player_y + 12, 30, 20),
        border_radius=4
    )

    # Wheels
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 55, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 55, 8, 22))


def create_traffic():
    lane = random.choice([-1, 0, 1])
    y = -100

    # Cars spawn in different road positions
    width = road_width(100)
    x = WIDTH // 2 + lane * width / 3

    color = random.choice([RED, YELLOW, (255, 120, 0)])

    traffic.append({
        "x": x,
        "y": y,
        "lane": lane,
        "color": color
    })


def draw_traffic():
    for car in traffic:
        y = car["y"]

        # Cars grow as they approach the screen
        scale = 0.5 + y / HEIGHT
        car_width = int(40 * scale)
        car_height = int(70 * scale)

        pygame.draw.rect(
            screen,
            car["color"],
            (car["x"] - car_width // 2,
             y,
             car_width,
             car_height),
            border_radius=6
        )

        # Traffic windshield
        pygame.draw.rect(
            screen,
            (120, 220, 255),
            (car["x"] - car_width // 3,
             y + car_height // 5,
             car_width // 1.5,
             car_height // 4)
        )


def update_traffic():
    global score, game_speed, game_over

    for car in traffic[:]:
        car["y"] += game_speed

        # Collision check
        car_rect = pygame.Rect(
            car["x"] - 22,
            car["y"],
            44,
            65
        )

        player_rect = pygame.Rect(
            player_x - player_width // 2,
            player_y,
            player_width,
            player_height
        )

        if player_rect.colliderect(car_rect):
            game_over = True

        # Remove cars that leave the screen
        if car["y"] > HEIGHT + 100:
            traffic.remove(car)
            score += 1

            if score % 5 == 0:
                game_speed += 0.5


def draw_ui():
    score_text = font.render(f"Score: {score}", True, WHITE)
    speed_text = small_font.render(f"Speed: {int(game_speed)}", True, WHITE)

    screen.blit(score_text, (20, 20))
    screen.blit(speed_text, (20, 60))


def restart_game():
    global player_x, traffic, score, game_speed, game_over

    player_x = WIDTH // 2
    traffic = []
    score = 0
    game_speed = 5
    game_over = False


# Main game loop
spawn_timer = 0

while True:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                restart_game()

    keys = pygame.key.get_pressed()

    if not game_over:
        # Player controls
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player within screen
        player_x = max(60, min(WIDTH - 60, player_x))

        # Traffic spawning
        spawn_timer += 1

        if spawn_timer > 50:
            create_traffic()
            spawn_timer = 0

        update_traffic()

    # Drawing
    draw_road()
    draw_traffic()
    draw_player()
    draw_ui()

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        title = font.render("GAME OVER", True, RED)
        restart = small_font.render("Press R to restart", True, WHITE)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2,
                            HEIGHT // 2 - 40))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2,
                              HEIGHT // 2 + 10))

    pygame.display.flip()import pygame
import random
import sys

pygame.init()

# Screen settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Highway Racer - Python")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)
small_font = pygame.font.SysFont("Arial", 22)

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GREEN = (40, 150, 40)
GRAY = (90, 90, 90)
RED = (220, 40, 40)
BLUE = (40, 100, 230)
YELLOW = (255, 220, 0)

# Game settings
player_width = 48
player_height = 85
player_x = WIDTH // 2
player_y = HEIGHT - 120
player_speed = 7

traffic = []
score = 0
game_speed = 5
game_over = False


def road_width(y):
    """Returns road width based on perspective."""
    factor = (y / HEIGHT)
    return 180 + factor * 440


def road_left(y):
    """Returns left edge of the road."""
    return WIDTH // 2 - road_width(y) // 2


def draw_road():
    screen.fill(GREEN)

    # Road shape
    road_points = [
        (WIDTH // 2 - 90, 0),
        (WIDTH // 2 + 90, 0),
        (WIDTH // 2 + 310, HEIGHT),
        (WIDTH // 2 - 310, HEIGHT)
    ]

    pygame.draw.polygon(screen, GRAY, road_points)

    # Road borders
    pygame.draw.line(screen, WHITE, road_points[0], road_points[3], 5)
    pygame.draw.line(screen, WHITE, road_points[1], road_points[2], 5)

    # Moving lane markings
    for i in range(12):
        y = (i * 65 + score * 5) % HEIGHT
        width = road_width(y)
        center = WIDTH // 2

        # Perspective scaling
        mark_width = max(2, int(5 + y / 100))
        mark_height = max(5, int(20 + y / 20))

        for lane in [-1, 1]:
            x = center + lane * width / 6
            pygame.draw.rect(
                screen,
                WHITE,
                (x - mark_width // 2, y, mark_width, mark_height)
            )


def draw_player():
    # Player car body
    pygame.draw.rect(
        screen, BLUE,
        (player_x - player_width // 2,
         player_y,
         player_width,
         player_height),
        border_radius=8
    )

    # Windshield
    pygame.draw.rect(
        screen, (120, 220, 255),
        (player_x - 15, player_y + 12, 30, 20),
        border_radius=4
    )

    # Wheels
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 55, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 55, 8, 22))


def create_traffic():
    lane = random.choice([-1, 0, 1])
    y = -100

    # Cars spawn in different road positions
    width = road_width(100)
    x = WIDTH // 2 + lane * width / 3

    color = random.choice([RED, YELLOW, (255, 120, 0)])

    traffic.append({
        "x": x,
        "y": y,
        "lane": lane,
        "color": color
    })


def draw_traffic():
    for car in traffic:
        y = car["y"]

        # Cars grow as they approach the screen
        scale = 0.5 + y / HEIGHT
        car_width = int(40 * scale)
        car_height = int(70 * scale)

        pygame.draw.rect(
            screen,
            car["color"],
            (car["x"] - car_width // 2,
             y,
             car_width,
             car_height),
            border_radius=6
        )

        # Traffic windshield
        pygame.draw.rect(
            screen,
            (120, 220, 255),
            (car["x"] - car_width // 3,
             y + car_height // 5,
             car_width // 1.5,
             car_height // 4)
        )


def update_traffic():
    global score, game_speed, game_over

    for car in traffic[:]:
        car["y"] += game_speed

        # Collision check
        car_rect = pygame.Rect(
            car["x"] - 22,
            car["y"],
            44,
            65
        )

        player_rect = pygame.Rect(
            player_x - player_width // 2,
            player_y,
            player_width,
            player_height
        )

        if player_rect.colliderect(car_rect):
            game_over = True

        # Remove cars that leave the screen
        if car["y"] > HEIGHT + 100:
            traffic.remove(car)
            score += 1

            if score % 5 == 0:
                game_speed += 0.5


def draw_ui():
    score_text = font.render(f"Score: {score}", True, WHITE)
    speed_text = small_font.render(f"Speed: {int(game_speed)}", True, WHITE)

    screen.blit(score_text, (20, 20))
    screen.blit(speed_text, (20, 60))


def restart_game():
    global player_x, traffic, score, game_speed, game_over

    player_x = WIDTH // 2
    traffic = []
    score = 0
    game_speed = 5
    game_over = False


# Main game loop
spawn_timer = 0

while True:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                restart_game()

    keys = pygame.key.get_pressed()

    if not game_over:
        # Player controls
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player within screen
        player_x = max(60, min(WIDTH - 60, player_x))

        # Traffic spawning
        spawn_timer += 1

        if spawn_timer > 50:
            create_traffic()
            spawn_timer = 0

        update_traffic()

    # Drawing
    draw_road()
    draw_traffic()
    draw_player()
    draw_ui()

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        title = font.render("GAME OVER", True, RED)
        restart = small_font.render("Press R to restart", True, WHITE)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2,
                            HEIGHT // 2 - 40))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2,
                              HEIGHT // 2 + 10))

    pygame.display.flip()import pygame
import random
import sys

pygame.init()

# Screen settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Highway Racer - Python")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)
small_font = pygame.font.SysFont("Arial", 22)

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GREEN = (40, 150, 40)
GRAY = (90, 90, 90)
RED = (220, 40, 40)
BLUE = (40, 100, 230)
YELLOW = (255, 220, 0)

# Game settings
player_width = 48
player_height = 85
player_x = WIDTH // 2
player_y = HEIGHT - 120
player_speed = 7

traffic = []
score = 0
game_speed = 5
game_over = False


def road_width(y):
    """Returns road width based on perspective."""
    factor = (y / HEIGHT)
    return 180 + factor * 440


def road_left(y):
    """Returns left edge of the road."""
    return WIDTH // 2 - road_width(y) // 2


def draw_road():
    screen.fill(GREEN)

    # Road shape
    road_points = [
        (WIDTH // 2 - 90, 0),
        (WIDTH // 2 + 90, 0),
        (WIDTH // 2 + 310, HEIGHT),
        (WIDTH // 2 - 310, HEIGHT)
    ]

    pygame.draw.polygon(screen, GRAY, road_points)

    # Road borders
    pygame.draw.line(screen, WHITE, road_points[0], road_points[3], 5)
    pygame.draw.line(screen, WHITE, road_points[1], road_points[2], 5)

    # Moving lane markings
    for i in range(12):
        y = (i * 65 + score * 5) % HEIGHT
        width = road_width(y)
        center = WIDTH // 2

        # Perspective scaling
        mark_width = max(2, int(5 + y / 100))
        mark_height = max(5, int(20 + y / 20))

        for lane in [-1, 1]:
            x = center + lane * width / 6
            pygame.draw.rect(
                screen,
                WHITE,
                (x - mark_width // 2, y, mark_width, mark_height)
            )


def draw_player():
    # Player car body
    pygame.draw.rect(
        screen, BLUE,
        (player_x - player_width // 2,
         player_y,
         player_width,
         player_height),
        border_radius=8
    )

    # Windshield
    pygame.draw.rect(
        screen, (120, 220, 255),
        (player_x - 15, player_y + 12, 30, 20),
        border_radius=4
    )

    # Wheels
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 55, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 55, 8, 22))


def create_traffic():
    lane = random.choice([-1, 0, 1])
    y = -100

    # Cars spawn in different road positions
    width = road_width(100)
    x = WIDTH // 2 + lane * width / 3

    color = random.choice([RED, YELLOW, (255, 120, 0)])

    traffic.append({
        "x": x,
        "y": y,
        "lane": lane,
        "color": color
    })


def draw_traffic():
    for car in traffic:
        y = car["y"]

        # Cars grow as they approach the screen
        scale = 0.5 + y / HEIGHT
        car_width = int(40 * scale)
        car_height = int(70 * scale)

        pygame.draw.rect(
            screen,
            car["color"],
            (car["x"] - car_width // 2,
             y,
             car_width,
             car_height),
            border_radius=6
        )

        # Traffic windshield
        pygame.draw.rect(
            screen,
            (120, 220, 255),
            (car["x"] - car_width // 3,
             y + car_height // 5,
             car_width // 1.5,
             car_height // 4)
        )


def update_traffic():
    global score, game_speed, game_over

    for car in traffic[:]:
        car["y"] += game_speed

        # Collision check
        car_rect = pygame.Rect(
            car["x"] - 22,
            car["y"],
            44,
            65
        )

        player_rect = pygame.Rect(
            player_x - player_width // 2,
            player_y,
            player_width,
            player_height
        )

        if player_rect.colliderect(car_rect):
            game_over = True

        # Remove cars that leave the screen
        if car["y"] > HEIGHT + 100:
            traffic.remove(car)
            score += 1

            if score % 5 == 0:
                game_speed += 0.5


def draw_ui():
    score_text = font.render(f"Score: {score}", True, WHITE)
    speed_text = small_font.render(f"Speed: {int(game_speed)}", True, WHITE)

    screen.blit(score_text, (20, 20))
    screen.blit(speed_text, (20, 60))


def restart_game():
    global player_x, traffic, score, game_speed, game_over

    player_x = WIDTH // 2
    traffic = []
    score = 0
    game_speed = 5
    game_over = False


# Main game loop
spawn_timer = 0

while True:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                restart_game()

    keys = pygame.key.get_pressed()

    if not game_over:
        # Player controls
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player within screen
        player_x = max(60, min(WIDTH - 60, player_x))

        # Traffic spawning
        spawn_timer += 1

        if spawn_timer > 50:
            create_traffic()
            spawn_timer = 0

        update_traffic()

    # Drawing
    draw_road()
    draw_traffic()
    draw_player()
    draw_ui()

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        title = font.render("GAME OVER", True, RED)
        restart = small_font.render("Press R to restart", True, WHITE)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2,
                            HEIGHT // 2 - 40))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2,
                              HEIGHT // 2 + 10))

    pygame.display.flip()import pygame
import random
import sys

pygame.init()

# Screen settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Highway Racer - Python")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)
small_font = pygame.font.SysFont("Arial", 22)

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GREEN = (40, 150, 40)
GRAY = (90, 90, 90)
RED = (220, 40, 40)
BLUE = (40, 100, 230)
YELLOW = (255, 220, 0)

# Game settings
player_width = 48
player_height = 85
player_x = WIDTH // 2
player_y = HEIGHT - 120
player_speed = 7

traffic = []
score = 0
game_speed = 5
game_over = False


def road_width(y):
    """Returns road width based on perspective."""
    factor = (y / HEIGHT)
    return 180 + factor * 440


def road_left(y):
    """Returns left edge of the road."""
    return WIDTH // 2 - road_width(y) // 2


def draw_road():
    screen.fill(GREEN)

    # Road shape
    road_points = [
        (WIDTH // 2 - 90, 0),
        (WIDTH // 2 + 90, 0),
        (WIDTH // 2 + 310, HEIGHT),
        (WIDTH // 2 - 310, HEIGHT)
    ]

    pygame.draw.polygon(screen, GRAY, road_points)

    # Road borders
    pygame.draw.line(screen, WHITE, road_points[0], road_points[3], 5)
    pygame.draw.line(screen, WHITE, road_points[1], road_points[2], 5)

    # Moving lane markings
    for i in range(12):
        y = (i * 65 + score * 5) % HEIGHT
        width = road_width(y)
        center = WIDTH // 2

        # Perspective scaling
        mark_width = max(2, int(5 + y / 100))
        mark_height = max(5, int(20 + y / 20))

        for lane in [-1, 1]:
            x = center + lane * width / 6
            pygame.draw.rect(
                screen,
                WHITE,
                (x - mark_width // 2, y, mark_width, mark_height)
            )


def draw_player():
    # Player car body
    pygame.draw.rect(
        screen, BLUE,
        (player_x - player_width // 2,
         player_y,
         player_width,
         player_height),
        border_radius=8
    )

    # Windshield
    pygame.draw.rect(
        screen, (120, 220, 255),
        (player_x - 15, player_y + 12, 30, 20),
        border_radius=4
    )

    # Wheels
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 15, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x - 26, player_y + 55, 8, 22))
    pygame.draw.rect(screen, BLACK,
                   (player_x + 18, player_y + 55, 8, 22))


def create_traffic():
    lane = random.choice([-1, 0, 1])
    y = -100

    # Cars spawn in different road positions
    width = road_width(100)
    x = WIDTH // 2 + lane * width / 3

    color = random.choice([RED, YELLOW, (255, 120, 0)])

    traffic.append({
        "x": x,
        "y": y,
        "lane": lane,
        "color": color
    })


def draw_traffic():
    for car in traffic:
        y = car["y"]

        # Cars grow as they approach the screen
        scale = 0.5 + y / HEIGHT
        car_width = int(40 * scale)
        car_height = int(70 * scale)

        pygame.draw.rect(
            screen,
            car["color"],
            (car["x"] - car_width // 2,
             y,
             car_width,
             car_height),
            border_radius=6
        )

        # Traffic windshield
        pygame.draw.rect(
            screen,
            (120, 220, 255),
            (car["x"] - car_width // 3,
             y + car_height // 5,
             car_width // 1.5,
             car_height // 4)
        )


def update_traffic():
    global score, game_speed, game_over

    for car in traffic[:]:
        car["y"] += game_speed

        # Collision check
        car_rect = pygame.Rect(
            car["x"] - 22,
            car["y"],
            44,
            65
        )

        player_rect = pygame.Rect(
            player_x - player_width // 2,
            player_y,
            player_width,
            player_height
        )

        if player_rect.colliderect(car_rect):
            game_over = True

        # Remove cars that leave the screen
        if car["y"] > HEIGHT + 100:
            traffic.remove(car)
            score += 1

            if score % 5 == 0:
                game_speed += 0.5


def draw_ui():
    score_text = font.render(f"Score: {score}", True, WHITE)
    speed_text = small_font.render(f"Speed: {int(game_speed)}", True, WHITE)

    screen.blit(score_text, (20, 20))
    screen.blit(speed_text, (20, 60))


def restart_game():
    global player_x, traffic, score, game_speed, game_over

    player_x = WIDTH // 2
    traffic = []
    score = 0
    game_speed = 5
    game_over = False


# Main game loop
spawn_timer = 0

while True:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                restart_game()

    keys = pygame.key.get_pressed()

    if not game_over:
        # Player controls
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player within screen
        player_x = max(60, min(WIDTH - 60, player_x))

        # Traffic spawning
        spawn_timer += 1

        if spawn_timer > 50:
            create_traffic()
            spawn_timer = 0

        update_traffic()

    # Drawing
    draw_road()
    draw_traffic()
    draw_player()
    draw_ui()

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        title = font.render("GAME OVER", True, RED)
        restart = small_font.render("Press R to restart", True, WHITE)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2,
                            HEIGHT // 2 - 40))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2,
                              HEIGHT // 2 + 10))

    pygame.display.flip()