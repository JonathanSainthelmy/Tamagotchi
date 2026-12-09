from machine import Pin, PWM
import time

# Change pin number to match your wiring (e.g., Pin 15 on Pico, Pin 4 on ESP32)
buzzer = PWM(Pin(14))

def play_tone(freq, duration_ms, pause_ms=20):
    if freq > 0:
        buzzer.freq(freq)
        buzzer.duty_u16(32768)  # 50% duty cycle (standard volume)
    time.sleep_ms(duration_ms)
    buzzer.duty_u16(0)          # Turn sound off
    time.sleep_ms(pause_ms)

def play_melody(notes):
    for freq, duration in notes:
        play_tone(freq, duration)
# --- BUTTON & UI ---
SFX_BEEP = [(1047, 50)]  # High C (Menu scroll / select)
SFX_CANCEL = [(523, 60), (392, 80)]

# --- CARE ACTIONS ---
# Eating: 3 cheerful ascending chirps
SFX_EAT = [(523, 80), (659, 80), (784, 120)]

# Happy / Playing mini-game win: Classic upbeat fanfare
SFX_HAPPY = [(523, 100), (659, 100), (784, 100), (1047, 250)]

# Medicine / Cured: Descending then resolving upward
SFX_HEAL = [(784, 100), (659, 100), (523, 100), (1047, 200)]

# --- ALERTS & NEGATIVE STATES ---
# Attention / Hungry / Poop: Urgent double-beep
SFX_ALERT = [(880, 120), (0, 80), (880, 120)]


# JUMP: Slow, wobbly low tones
SFX_JUMP = [(330, 200), (311, 200), (294, 300)]



# Sleep: Soft, descending lullaby
SFX_SLEEP = [(659, 250), (587, 250), (523, 400)]

# Death / Departure: Sad, slow descending progression
SFX_DEATH = [(392, 300), (370, 300), (349, 300), (330, 600)]
