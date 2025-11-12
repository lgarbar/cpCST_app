import pygame
import sys
from random import shuffle

# General setup
pygame.init()
clock = pygame.time.Clock()

# Getting monitor resolution
screen_width = 1920
screen_height = 1080

# Using monitor resolution to determine fixation locations
fixation_loc = {1: [screen_width // 10, screen_height // 10],
                2: [5 * screen_width // 10, screen_height // 10],
                3: [9 * screen_width // 10, screen_height // 10],
                4: [screen_width // 10, 5 * screen_height // 10],
                5: [5 * screen_width // 10, 5 * screen_height // 10],
                6: [9 * screen_width // 10, 5 * screen_height // 10],
                7: [screen_width // 10, 9 * screen_height // 10],
                8: [5 * screen_width // 10, 9 * screen_height // 10],
                9: [9 * screen_width // 10, 9 * screen_height // 10]}
locations = (list(range(1, 10)))
shuffle(locations)

# Setting up variables
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Eyetracking Calibration")
font = pygame.font.Font('freesansbold.ttf', screen_width // 32)
run = True
first = True
start = False
fix = False
end = False
manual = False
update = 0
ind = 0


def fixation_cross():
    pygame.draw.line(screen, (0, 0, 0), (screen_width // 2, screen_height // 2 - 80),
                     (screen_width // 2, screen_height // 2 + 80), 20)
    pygame.draw.line(screen, (0, 0, 0), (screen_width // 2 - 80, screen_height // 2),
                     (screen_width // 2 + 80, screen_height // 2), 20)


# Running animation
while run:
    # Key Presses
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                run = False
            if first is True or end is True:
                if event.key == pygame.K_SPACE:
                    ind = 0
                    end = False
                    first = False
                    fix = True
            if first is True or end is True:
                if event.key == pygame.K_m:
                    ind = 0
                    end = False
                    first = False
                    fix = True
                    manual = True
            if manual is True:
                if event.key == pygame.K_m:
                    ind += 1
                    fix = False

    # Animating screen
    screen.fill((200, 200, 200))

    if start is True:
        update += 0.1
        if update >= 7:
            ind += 1
            update = 0
        if ind < 9:
            pygame.draw.circle(screen, (0, 0, 0),
                               (fixation_loc[locations[ind]][0],
                                fixation_loc[locations[ind]][1]), screen_width // 20)
            pygame.draw.circle(screen, (255, 255, 255),
                               (fixation_loc[locations[ind]][0],
                                fixation_loc[locations[ind]][1]), screen_width // 21)
            pygame.draw.circle(screen, (0, 0, 0),
                               (fixation_loc[locations[ind]][0],
                                fixation_loc[locations[ind]][1]), screen_width // 150)
        else:
            start = False
            end = True
    if manual is True:
        if ind < 2:
            fix = True
        elif 2 <= ind < 11:
            pygame.draw.circle(screen, (0, 0, 0),
                               (fixation_loc[locations[ind - 2]][0],
                                fixation_loc[locations[ind - 2]][1]), screen_width // 20)
            pygame.draw.circle(screen, (255, 255, 255),
                               (fixation_loc[locations[ind - 2]][0],
                                fixation_loc[locations[ind - 2]][1]), screen_width // 21)
            pygame.draw.circle(screen, (0, 0, 0),
                               (fixation_loc[locations[ind - 2]][0],
                                fixation_loc[locations[ind - 2]][1]), screen_width // 150)
        else:
            manual = False
            end = True
    if fix is True:
        fixation_cross()
        if manual is False:
            update += 0.1
            if update >= 7:
                update = 0
                fix = False
                start = True
    if first is True:
        text_start_1 = font.render('Press the "space bar" to begin the',
                                   True, 'black')
        text_start_2 = font.render('automatic calibration sequence,',
                                   True, 'black')
        text_start_3 = font.render('or press the "m" key to begin manual calibration.',
                                   True, 'black')
        screen.blit(text_start_1, (2 * screen_width // 10, 4 * screen_height // 10))
        screen.blit(text_start_2, (2 * screen_width // 10, 5 * screen_height // 10))
        screen.blit(text_start_3, (screen_width // 10, 7 * screen_height // 10))
    if end is True:
        text_end_1 = font.render('Sequence is over.', True, 'black')
        text_end_2 = font.render('Press the "space bar" to perform auto calibration again,',
                                 True, 'black')
        text_end_3 = font.render('Press the "m" key to perform manual calibration again,',
                                 True, 'black')
        text_end_4 = font.render('or press "esc" to exit window.',
                                 True, 'black')
        screen.blit(text_end_1, (screen_width // 2.9, screen_height // 2.5))
        screen.blit(text_end_2, (screen_width // 11.5, screen_height // 2))
        screen.blit(text_end_3, (screen_width // 11, screen_height // 1.65))
        screen.blit(text_end_4, (screen_width // 3.5, screen_height // 1.4))
    pygame.display.flip()
    clock.tick(60)
