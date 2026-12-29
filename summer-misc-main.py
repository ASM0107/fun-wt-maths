import pygame
import sys

# Game settings
WIDTH, HEIGHT = 960, 540
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2.5D Fighter Prototype")
clock = pygame.time.Clock()

# Player placeholders
player1_rect = pygame.Rect(200, 400, 60, 120)
player2_rect = pygame.Rect(700, 400, 60, 120)

# Player settings
PLAYER_SPEED = 6
JUMP_POWER = 18
GRAVITY = 1
GROUND_Y = 400

# Player states
player1_vel = [0, 0]
player1_on_ground = True
player2_vel = [0, 0]
player2_on_ground = True

# Controls
# Player 1: A/D (left/right), W (jump), S (crouch)
# Player 2: Left/Right arrows, Up (jump), Down (crouch)

# Main loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # Player 1 movement
    if keys[pygame.K_a]:
        player1_rect.x -= PLAYER_SPEED
    if keys[pygame.K_d]:
        player1_rect.x += PLAYER_SPEED
    if keys[pygame.K_w] and player1_on_ground:
        player1_vel[1] = -JUMP_POWER
        player1_on_ground = False
    if keys[pygame.K_s] and player1_on_ground:
        # Crouch (shrink height)
        player1_rect.height = 60
    else:
        player1_rect.height = 120

    # Player 2 movement
    if keys[pygame.K_LEFT]:
        player2_rect.x -= PLAYER_SPEED
    if keys[pygame.K_RIGHT]:
        player2_rect.x += PLAYER_SPEED
    if keys[pygame.K_UP] and player2_on_ground:
        player2_vel[1] = -JUMP_POWER
        player2_on_ground = False
    if keys[pygame.K_DOWN] and player2_on_ground:
        player2_rect.height = 60
    else:
        player2_rect.height = 120

    # Apply gravity and vertical movement
    for rect, vel, on_ground in [
        (player1_rect, player1_vel, player1_on_ground),
        (player2_rect, player2_vel, player2_on_ground)
    ]:
        vel[1] += GRAVITY
        rect.y += vel[1]
        if rect.y >= GROUND_Y:
            rect.y = GROUND_Y
            vel[1] = 0
            if rect is player1_rect:
                player1_on_ground = True
            else:
                player2_on_ground = True
        else:
            if rect is player1_rect:
                player1_on_ground = False
            else:
                player2_on_ground = False

    # Draw background
    screen.fill((30, 30, 40))

    # Draw players (placeholder rectangles)
    pygame.draw.rect(screen, RED, player1_rect)
    pygame.draw.rect(screen, BLUE, player2_rect)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit() 