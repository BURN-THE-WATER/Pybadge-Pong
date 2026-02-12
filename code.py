#############################################################################################################################
# Kaleb Bourgeois                                                                                                           #
# Computer Science 20                                                                                                       #
# Friday, January 16th, 2026                                                                                                #
#                                                                                                                           #
# SDS/Major project                                                                                                         #
# Purpose: Research a topic related to computer science and create the best product you can                                 #
# What I did: Built Pong on a pybadge                                                                                       #
#############################################################################################################################

# Imports
import board
import displayio
import adafruit_imageload
import keypad
import neopixel
import time
import terminalio
from adafruit_display_text import label
import random

# Functions
def reset_ball():
    '''Completely resets the ball'''
    # Declaring globals
    global ball_color, ball_move, x_speed, y_speed, ball_x, ball_y
    speed_modifier = 10
    ball_color = ball_color_set(ball_color)
    ball.x = round(SCREEN_WIDTH/2 - 8)
    ball.y = round(SCREEN_HEIGHT/2 - 8)
    ball_move = True
    x_speed = 0

    # Picking a random speed that does not result in the game softlocking itself due to the ball bouncing up
    while x_speed == 0:
        x_speed = (random.randint(-10, 10)/speed_modifier)
        y_speed = (random.randint(-10, 10)/speed_modifier)

    # putting ball in middle of screen
    ball_x = round(SCREEN_WIDTH/2 - 8)
    ball_y = round(SCREEN_HEIGHT/2 - 8)

# Setting paddle color
def paddle_color_set(the_paddle, color):
    '''Sets the_paddle's color to red, white, or black depending on the value of color'''
    if color == "red":
        for y_level in range(the_paddle.height):
            the_paddle[0,y_level] = 1
    if color == "black":
        for y_level in range(the_paddle.height):
            the_paddle[0,y_level] = 0
    if color == "white":
        for y_level in range(the_paddle.height):
            the_paddle[0,y_level] = 2

# Setting ball color
def ball_color_set(color):
    '''Sets the ball color to white (-1), black ("hidden"), or red (-1)'''
    # red
    if color == 1:
        ball.hidden = False
        ball[1] = 2
        ball[2] = 2
        ball[0] = 0
        return color
    # white
    if color == -1:
        ball.hidden = False
        ball[0] = 1
        ball[1] = 2
        ball[2] = 2
        return color
    # hidden
    if color == 0:
        ball.hidden = True
        return color

# The function that handles moving the ball and bounce physics (I honestly should have done this outside a function)
def move_ball(x, y, x_velocity, y_velocity):
    '''returns the new x and y of the ball based on its current x/y and their velocities.'''
    # Declaring global variables
    global p1_moving_up, p1_moving_down, p2_moving_up, p2_moving_down, bounce_marker, ball_color
    
    # Handling all the physics for bouncing off the paddles. Bounce marker is a cooldown so the ball dosnt bounce inside the paddle hundreds of times and gain infinite speed
    if ((player_one_paddle.x - (8-abs(x_speed)) < x < player_one_paddle.x + 8 and player_one_paddle.y < y < player_one_paddle.y + 40) or (player_two_paddle.x + (abs(x_speed)) > x > player_two_paddle.x - 8 and player_two_paddle.y < y < player_two_paddle.y + 40)) and time.monotonic() > bounce_marker + 0.2:
        if p1_moving_up or p2_moving_up:
            y_velocity -= 0.1
        if p2_moving_down or p1_moving_down:
            y_velocity += 0.1

        # Setting bounce cooldown using time.monotonic (a clock that can only go forward)
        bounce_marker = time.monotonic()

        # Making the paddles and ball flash when they touch
        if ball_color == -1:
            ball_color = ball_color_set(1)
            paddle_color_set(player_one_paddle, "red")
            paddle_color_set(player_two_paddle, "red")
        else:
            ball_color = ball_color_set(-1)
            paddle_color_set(player_one_paddle, "white")
            paddle_color_set(player_two_paddle, "white")

        # Making the ball slightly increase in speed and reverse in x position
        x_velocity = x_velocity * -1.067

    # Bouncing off the walls
    if y + y_velocity < 2 or y + y_velocity > SCREEN_HEIGHT - 8:
        y_velocity = y_velocity * -1

    # preparing variables for output
    new_x = x + x_velocity
    new_y = y + y_velocity
    
    # Outputting variables
    return new_x, new_y, x_velocity, y_velocity


# variables
SCREEN_WIDTH = 160
SCREEN_HEIGHT = 128

bounce_marker = 0

p2_moving_up = False
p2_moving_down = False

p1_moving_up = False
p1_moving_down = False

start_pressed = False
game_start = False

ball_color = 1

p1_score = 0
p2_score = 0

# Creating blank text for the scoreboard
scoreboard = ""
win_text = ""
start_text = ''

# Setting font
font = terminalio.FONT

# Setting up scoreboard
scoreboard_color = 0xFFFFFF
scoreboard_area = label.Label(font, text=scoreboard, color=scoreboard_color)
scoreboard_area.x = 50
scoreboard_area.y = 5

# Setting up the "you won" label
win_color = 0xFF0000
win_text_area = label.Label(font, text=win_text, color=win_color, scale=2)
win_text_area.x = int(SCREEN_WIDTH/2 - 50)
win_text_area.y = int(SCREEN_HEIGHT/2)

# Setting up the "press start" label
start_color = 0xFFFFFF
start_text_area = label.Label(font, text = start_text, color=start_color, scale = 2)
start_text_area.x = int(SCREEN_WIDTH/2 - 67)
start_text_area.y = int(SCREEN_HEIGHT/2 - 30)

# Creating the text group and adding all the labels to it
text_group = displayio.Group()
text_group.append(scoreboard_area)
text_group.append(win_text_area)
text_group.append(start_text_area)


# Setting up the keypad package to read button input
BUTTON = keypad.ShiftRegisterKeys(clock=board.BUTTON_CLOCK, data=board.BUTTON_OUT, latch=board.BUTTON_LATCH, key_count=8, value_to_latch=True, value_when_pressed=True)

# Setting up neopixel to control onboard LED
led = neopixel.NeoPixel(board.NEOPIXEL, 1, brightness = 0.1)

# Adding the display
display = board.DISPLAY

# Loading the paddle sprite sheet into memory
paddle, paddle_palette = adafruit_imageload.load('pong_assests/paddle.bmp', bitmap=displayio.Bitmap, palette=displayio.Palette)
 
# Loading the ball sprite sheet into memory (to do) 
ball, ball_palette = adafruit_imageload.load('pong_assests/ball.bmp', bitmap = displayio.Bitmap, palette=displayio.Palette)

# Creating the player one and player two tilegrids
player_one_paddle = displayio.TileGrid(paddle, pixel_shader=paddle_palette, width=1, height=3, tile_width=8, tile_height=12)
player_two_paddle = displayio.TileGrid(paddle, pixel_shader=paddle_palette, width=1, height=3, tile_width=8, tile_height=12)

# Creating the ball tilegrid
ball = displayio.TileGrid(ball, pixel_shader=ball_palette, width=1, height=3, tile_width=8, tile_height=8)

# Creating the paddle group (kinda unnessicary at this point but nice to have)
paddle_group = displayio.Group()

# Adding both Tilegrids to the paddle group
paddle_group.append(player_one_paddle)
paddle_group.append(player_two_paddle)

# Creating the ball group (only for if I add multiple balls, could break functionality at this point)
ball_group = displayio.Group()

# adding the ball to the group
ball_group.append(ball)

# Creating the final group that will display on screen
group = displayio.Group()

# adding the other groups to the final group
group.append(ball_group)
group.append(paddle_group)
group.append(text_group)


# Properly setting the paddles (color and position)
paddle_color_set(player_one_paddle, "red")
paddle_color_set(player_two_paddle, "red")

player_one_paddle.x = 10
player_one_paddle.y = round(SCREEN_HEIGHT/2)

player_two_paddle.x = SCREEN_WIDTH - 22
player_two_paddle.y = round(SCREEN_HEIGHT/2)

# resetting the ball
reset_ball()

# Adding the final group to the screen
display.root_group = group

# Main loop
while True:
    # Setting up events
    event = BUTTON.events.get()

    # Changing LED color
    led[0] = (255, 0, 0)

    # Handling button input
    if event:
        if event.key_number == 1:
            p2_moving_up = event.pressed
        if event.key_number == 0:
            p2_moving_down = event.pressed
        if event.key_number == 6:
            p1_moving_up = event.pressed
        if event.key_number == 5:
            p1_moving_down = event.pressed
        if event.key_number == 2:
            start_pressed = event.pressed

    # Translating input to variables in order to debounce button input (Button triggering hundreds of times and lagging out the game)
    if start_pressed == True:
        game_start = True
    if game_start == False and start_text_area.text == "":
        start_text_area.text = "Press Start"

    # Checking if game has started     
    if game_start == True:
        start_text_area.text = ""

        # Handling player 2 paddle movement
        if p2_moving_up == True and player_two_paddle.y > 1:
            player_two_paddle.y -= 1
        if p2_moving_down == True and player_two_paddle.y < 92:
            player_two_paddle.y += 1

        # Handling player 1 paddle movement
        if p1_moving_up == True and player_one_paddle.y > 1:
            player_one_paddle.y -= 1
        if p1_moving_down == True and player_one_paddle.y < 92:
            player_one_paddle.y += 1

        # Everything that has to do with ball movement
        if ball_move == True:
            # Plugging speed and such into the ball movement function
            ball_x, ball_y, x_speed, y_speed = move_ball(ball_x, ball_y, x_speed, y_speed)

            # Setting the ball x and y (needs to be rounded because half pixels dont exist)
            ball.x = round(ball_x)
            ball.y = round(ball_y)

            # Scoring for p1 if ball is beyond p2 paddle
            if ball.x > SCREEN_WIDTH - 8:
                ball_move = False
                p1_score += 1
                scoreboard_area.text = f"P1:{p1_score}  P2:{p2_score}"
                reset_ball()
                time.sleep(3)

            # Scoring if ball is beyond paddles
            if ball.x < 8:
                ball_move = False
                p2_score += 1
                scoreboard_area.text = f"P1:{p1_score}  P2:{p2_score}"
                reset_ball()
                time.sleep(3)

        # Determining if p1 has won and displaying the result. Tidys up the screen and moves ball to middle
        if p1_score == 5:
            ball_move = False
            win_text_area.text = "P1 Wins!"
            reset_ball()
            paddle_group.hidden = True
            ball_group.hidden = True

        # Determining if p2 has won and displaying the result. Tidys up the screen and moves ball to middle
        if p2_score == 5:
            ball_move = False
            win_text_area.text = "P2 Wins!"
            reset_ball()
            paddle_group.hidden = True
            ball_group.hidden = True

    # Time.sleep to nerf paddle speed
    time.sleep(0.0067)