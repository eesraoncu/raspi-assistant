# core/behavior.py
from command_system import parse_intent
from core import gpio_control
from database.db import Database

db = Database()

def execute_intent(text):
    intent = parse_intent(text)

    db.log("INTENT_DETECTED", f"{intent}")

    if intent == "LAMP_ON":
        gpio_control.light_on()
    elif intent == "LAMP_OFF":
        gpio_control.light_off()
    elif intent == "TV_ON":
        gpio_control.tv_on()
    elif intent == "TV_OFF":
        gpio_control.tv_off()
    elif intent == "WATER_ON":
        gpio_control.water_on()
    elif intent == "WATER_OFF":
        gpio_control.water_off()
    else:
        db.log("INTENT_UNKNOWN", text)
