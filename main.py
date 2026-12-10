import machine
from machine import Pin, SoftI2C, ADC, Pin
from machine_i2c_lcd import I2cLcd
import time
from time import sleep
from sprites import animations
import random
import sound


I2C_ADDR = 0x27
I2C_NUM_ROWS = 2
I2C_NUM_COLS = 16

# I2C and LCD

i2c = SoftI2C(sda=Pin.board.A4, scl=Pin.board.A5, freq=400000)

lcd = I2cLcd(i2c, I2C_ADDR, I2C_NUM_ROWS, I2C_NUM_COLS)

adc = ADC(Pin.board.A0)
adc.atten(ADC.ATTN_11DB)


# Buttons

button1 = machine.Pin(Pin.board.D2, machine.Pin.IN, machine.Pin.PULL_DOWN)
button2 = machine.Pin(Pin.board.D3, machine.Pin.IN, machine.Pin.PULL_DOWN)
button3 = machine.Pin(Pin.board.D4, machine.Pin.IN, machine.Pin.PULL_DOWN)

# Tamagotchi states

current_animation = "normal";
MAX_FULLNESS = 10
MAX_HAPPINESS = 10
fullness = MAX_FULLNESS
happiness = MAX_HAPPINESS
is_alive = True

# Helper functions

def clear_row(row):

    lcd.move_to(0, row)
    lcd.putstr(" " * 16)

def get_hand_delay(sweet_spot_low, sweet_spot_high, value):

    if value < sweet_spot_low:
        return 0.1 + (0.4 * value / sweet_spot_low)
    elif value > sweet_spot_high:
        return 0.5 - 0.4 * (value - sweet_spot_high) / (4095 - sweet_spot_high)
    else:
        return 0.5

junimo_frame = 0
hand_slot = 4

def set_hand(delay, mood):

    global junimo_frame

    hand_animation, hand_positions_set = animations["hand"]
    junimo_animation, junimo_positions = animations[mood]

    for positions in hand_positions_set:
        clear_row(1)
        draw_frame(junimo_animation[junimo_frame % len(junimo_animation)], junimo_positions, 0)

        clear_row(0)
        draw_frame(hand_animation, positions, hand_slot)

        junimo_frame += 1
        wait(int(delay * 1000))

def draw_frame(frames, positions, start_slot=0):

    for position, frame in enumerate(frames):
        lcd.custom_char(position + start_slot, bytearray(frame))

    for position, (col, row) in enumerate(positions):
        lcd.move_to(col, row)
        lcd.putchar(chr(position + start_slot))

def set_animation(animation):

    frames, positions = animations[animation]

    if animation == "dead":
        draw_frame(frames, positions)
        return;

    for frame in frames:
        draw_frame(frame, positions)
        wait(500)

def get_average_pot_value(adc):
    sum = 0
    passes = 30
    for i in range(0,passes):
        sum += adc.read()
    return sum // passes

def new_sweet_spot():
    MIN_SWEET_SPOT = 500
    MAX_SWEET_SPOT = 3500
    sweet_spot = random.randint(MIN_SWEET_SPOT, MAX_SWEET_SPOT)
    print(sweet_spot)
    return sweet_spot

def get_mood(value):
    if sweet_spot_low <= value <= sweet_spot_high:
        return "petting_happy"
    return "petting_sad"

def play(sfx):
    sound.play_melody(sfx)

buttons_pressed = [False, False, False]
prev_values = [button1.value(), button2.value(), button3.value()]

def check_button_values():
    global last_idle_check
    buttons = (button1, button2, button3)
    for i, button in enumerate(buttons):
        curr = button.value()
        if curr != prev_values[i] and curr:
            buttons_pressed[i] = True
            last_idle_check = time.ticks_ms()
        prev_values[i] = curr

def wait(wait_time):
    start = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start) < wait_time:
        check_button_values()

STATS_INTERVAL = 30000
last_stats_check = time.ticks_ms()

def update_stats():
    global fullness, happiness, STATS_INTERVAL, is_alive, last_stats_check
    if time.ticks_diff(time.ticks_ms(), last_stats_check) >= STATS_INTERVAL:
        fullness = max(0, fullness - 1)
        happiness = max(0, happiness - 1)

        if fullness == 0 or happiness == 0:
            is_alive = False

        last_stats_check = time.ticks_add(last_stats_check, STATS_INTERVAL)

def new_junimo():
    global current_animation, fullness, happiness, is_alive, last_stats_check
    current_animation = "normal";
    fullness = MAX_FULLNESS
    happiness = MAX_HAPPINESS
    is_alive = True
    last_stats_check = time.ticks_ms()


IDLE_INTERVAL = 60000
last_idle_check = time.ticks_ms()



lcd.clear()
play(sound.SFX_STOP)
is_idle = False

while True:

    if not is_idle:

        if not is_alive:
            play(sound.SFX_DEATH)
            lcd.clear()
            set_animation("dead")
            time.sleep(3)
            lcd.clear()
            lcd.putstr("Junimo is dead!")
            time.sleep(3)
            buttons_pressed[0] = buttons_pressed[1] = buttons_pressed[2] = False
            while not any (buttons_pressed):
                check_button_values()
            buttons_pressed[0] = buttons_pressed[1] = buttons_pressed[2] = False
            new_junimo()
            lcd.clear()
            continue

        update_stats()

        if time.ticks_diff(time.ticks_ms(), last_idle_check) >= IDLE_INTERVAL:
            lcd.clear()
            play(sound.SFX_SLEEP)
            is_idle = True
            continue

        set_animation("normal")
        check_button_values()

        if buttons_pressed[0]:
            play(sound.SFX_BEEP)
            lcd.move_to(0,0)
            lcd.putstr(f"Fullness : {fullness}")
            lcd.move_to(0,1)
            lcd.putstr(f"Happiness : {happiness}")
            wait(3000)
            lcd.clear()
            pass
        buttons_pressed[0] = False

        if buttons_pressed[1]:
            if fullness == MAX_FULLNESS:
                lcd.clear()
                lcd.putstr("Already full!")
                wait(3000)
                lcd.clear()
            else:
                lcd.clear()
                play(sound.SFX_EAT)
                set_animation("eating")
                lcd.clear()
                lcd.putstr("Junimo ate!")
                wait(2500)
                lcd.clear()
                fullness = MAX_FULLNESS
            pass
        buttons_pressed[1] = False

        if buttons_pressed[2]:
            if happiness == MAX_HAPPINESS:
                lcd.clear()
                lcd.putstr("Already happy!")
                wait(3000)
                lcd.clear()
            else:
                sweet_spot = new_sweet_spot()
                SWEET_SPOT_WIDTH = 500
                sweet_spot_low = sweet_spot - (SWEET_SPOT_WIDTH / 2)
                sweet_spot_high = sweet_spot + (SWEET_SPOT_WIDTH / 2)
                is_happy_start = None
                while True:
                    pot_value = get_average_pot_value(adc)
                    delay = get_hand_delay(sweet_spot_low, sweet_spot_high, pot_value)
                    set_hand(delay, get_mood(pot_value))
                    in_interval = sweet_spot_low <= pot_value <= sweet_spot_high
                    if in_interval:
                        if is_happy_start == None:
                            is_happy_start = time.ticks_ms()
                            play(sound.SFX_HAPPY)
                        elif time.ticks_diff(time.ticks_ms(),is_happy_start) >= 5000:
                            lcd.clear()
                            lcd.putstr("Junimo is happy!")
                            wait(3000)
                            happiness = MAX_HAPPINESS
                            break
                    else:
                        is_happy_start = None
                lcd.clear()
                last_idle_check = time.ticks_ms()
            pass
        buttons_pressed[2] = False



    else:

        set_animation("sleeping")
        update_stats()
        check_button_values()

        if buttons_pressed[0] or buttons_pressed[1] or buttons_pressed[2]:
            buttons_pressed[0] = False
            buttons_pressed[1] = False
            buttons_pressed[2] = False
            last_idle_check = time.ticks_ms()
            is_idle = False





















