# core/gpio_control.py
import subprocess

import RPi.GPIO as GPIO

from config.settings import TV_CONTROL_MODE, TV_IR_REMOTE_NAME
from database.db import Database

db = Database()

GPIO.setmode(GPIO.BCM)

PIN_LAMP = 17
PIN_WATER = 22
PIN_TV = 27 if TV_CONTROL_MODE == "relay" else None
PIN_SOIL_SENSOR = 23

GPIO.setup(PIN_LAMP, GPIO.OUT)
GPIO.setup(PIN_WATER, GPIO.OUT)
GPIO.setup(PIN_SOIL_SENSOR, GPIO.IN)
if PIN_TV is not None:
    GPIO.setup(PIN_TV, GPIO.OUT)


def light_on():
    GPIO.output(PIN_LAMP, GPIO.HIGH)
    db.log("LAMP_ON", "Lamba açıldı")


def light_off():
    GPIO.output(PIN_LAMP, GPIO.LOW)
    db.log("LAMP_OFF", "Lamba kapatıldı")


def water_on():
    GPIO.output(PIN_WATER, GPIO.HIGH)
    db.log("WATER_ON", "Sulama başlatıldı")


def water_off():
    GPIO.output(PIN_WATER, GPIO.LOW)
    db.log("WATER_OFF", "Sulama kapatıldı")


def tv_on():
    if TV_CONTROL_MODE == "relay" and PIN_TV is not None:
        GPIO.output(PIN_TV, GPIO.HIGH)
    else:
        _send_ir("KEY_POWER")
    db.log("TV_ON", f"TV {TV_CONTROL_MODE} ile açıldı")


def tv_off():
    if TV_CONTROL_MODE == "relay" and PIN_TV is not None:
        GPIO.output(PIN_TV, GPIO.LOW)
    else:
        _send_ir("KEY_POWER")
    db.log("TV_OFF", f"TV {TV_CONTROL_MODE} ile kapatıldı")
    
def read_soil_sensor():
    state = GPIO.input(PIN_SOIL_SENSOR)
    is_dry = not bool(state)
    
    percentage = 0 if is_dry else 100
    db.add_sensor_value("soil", percentage)
    
    return is_dry


def cleanup():
    GPIO.cleanup()
    db.log("GPIO_CLEANUP", "GPIO pinleri temizlendi")


def _send_ir(key: str):
    subprocess.run(["irsend", "SEND_ONCE", TV_IR_REMOTE_NAME, key], check=True)
