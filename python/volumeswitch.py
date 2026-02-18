#!/usr/bin/python3

import RPi.GPIO as GPIO
from time import sleep
import subprocess

# ---------------- GPIO SETUP ----------------
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BOARD)

VOL_DOWN_PIN = 12
VOL_UP_PIN   = 16

GPIO.setup(VOL_DOWN_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(VOL_UP_PIN,   GPIO.IN, pull_up_down=GPIO.PUD_UP)

# ---------------- SETTINGS ----------------
VOLUME_STEP = 5      # percent per press
SLEEP_TIME  = 0.25   # debounce / repeat delay

# ---------------- AUDIO HELPERS ----------------
def get_volume():
    try:
        result = subprocess.run(
            ["pactl", "get-sink-volume", "@DEFAULT_SINK@"],
            capture_output=True,
            text=True
        )
        # extract first percentage found
        return int(result.stdout.split('%')[0].split()[-1])
    except Exception:
        return 0

def set_volume(vol):
    vol = max(0, min(100, vol))
    subprocess.run(
        ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{vol}%"]
    )
    print(f"Volume set to {vol}%")

# ---------------- MAIN LOOP ----------------
print("GPIO volume control started")

try:
    while True:
        vol = get_volume()

        vol_down = not GPIO.input(VOL_DOWN_PIN)  # pressed = LOW
        vol_up   = not GPIO.input(VOL_UP_PIN)

        if vol_up and vol < 100:
            set_volume(vol + VOLUME_STEP)
            sleep(SLEEP_TIME)

        elif vol_down and vol > 0:
            set_volume(vol - VOLUME_STEP)
            sleep(SLEEP_TIME)

        sleep(0.05)

except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()
