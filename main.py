# Rui Santos & Sara Santos - Random Nerd Tutorials
# Complete project details at https://RandomNerdTutorials.com/micropython-i2c-lcd-esp32-esp8266/
import machine
from machine import Pin, SoftI2C
from machine_i2c_lcd import I2cLcd
import time
from time import sleep
from sprites import NORMAL_FRAMES

# Define the LCD I2C address and dimensions
I2C_ADDR = 0x27
I2C_NUM_ROWS = 2
I2C_NUM_COLS = 16

# Initialize I2C and LCD objects
i2c = SoftI2C(sda=Pin.board.A4, scl=Pin.board.A5, freq=400000)

# for ESP8266, uncomment the following line
#i2c = SoftI2C(sda=Pin(4), scl=Pin(5), freq=400000)

lcd = I2cLcd(i2c, I2C_ADDR, I2C_NUM_ROWS, I2C_NUM_COLS)

TILE_POSITIONS = [
    (0, 0), (1, 0), (2, 0),
    (0, 1), (1, 1), (2, 1), (3, 1),
]

def draw_frame(frame_tiles):
    for slot, bitmap in enumerate(frame_tiles):
        lcd.custom_char(slot, bytearray(bitmap))

    for slot, (col, row) in enumerate(TILE_POSITIONS):
        lcd.move_to(col, row)
        lcd.putchar(chr(slot))


while True:
    for frame in NORMAL_FRAMES:
        draw_frame(frame)
        time.sleep(0.7)  
        lcd.clear()


