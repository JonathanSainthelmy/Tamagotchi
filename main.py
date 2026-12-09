# Rui Santos & Sara Santos - Random Nerd Tutorials
# Complete project details at https://RandomNerdTutorials.com/micropython-i2c-lcd-esp32-esp8266/
import machine
from machine import Pin, SoftI2C, ADC, Pin
from machine_i2c_lcd import I2cLcd
import time
from time import sleep
from sprites import animations
import random
import sound


# Define the LCD I2C address and dimensions
I2C_ADDR = 0x27
I2C_NUM_ROWS = 2
I2C_NUM_COLS = 16

# Initialize I2C and LCD objects
i2c = SoftI2C(sda=Pin.board.A4, scl=Pin.board.A5, freq=400000)

lcd = I2cLcd(i2c, I2C_ADDR, I2C_NUM_ROWS, I2C_NUM_COLS)

adc = ADC(Pin.board.A0)
adc.atten(ADC.ATTN_11DB)

current_animation = "petting";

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
        time.sleep(delay)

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
    return sweet_spot

def get_mood(value):
    if sweet_spot_low <= value <= sweet_spot_high:
        return "petting_happy"
    return "petting_sad"


lcd.clear()

sweet_spot = new_sweet_spot()
SWEET_SPOT_WIDTH = 400
sweet_spot_low = sweet_spot - (SWEET_SPOT_WIDTH / 2)
sweet_spot_high = sweet_spot + (SWEET_SPOT_WIDTH / 2)

while True:

    pot_value = get_average_pot_value(adc)
    delay = get_hand_delay(sweet_spot_low, sweet_spot_high, pot_value)
    set_hand(delay, get_mood(pot_value))
    print(pot_value, delay)

# Pont vers sounds.py : les sons se jouent avec sounds.play_melody(...)
# Exemple : jouer un son selon l'action
def jouer(sfx):
    sounds.play_melody(sfx)

# --- Programme principal ---
jouer(sound.SFX_BEEP)      # son de démarrage / test

# Exemples d'utilisation dans ta logique de jeu :
# jouer(sounds.SFX_EAT)
# jouer(sounds.SFX_HAPPY)
# jouer(sounds.SFX_ALERT)
while True:
    time.sleep_ms(100)








