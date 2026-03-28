from dotenv import load_dotenv, find_dotenv
import os
import json
import time
import paho.mqtt.client as mqtt

load_dotenv(find_dotenv())

BROKER_IP = os.getenv("BROKER_IP")
PORT = int(os.getenv("PORT", 1883))
TOPIC = os.getenv("TOPIC")

client = mqtt.Client()
client.connect(BROKER_IP, PORT, 60)
client.loop_start()

# ================= STATE =================
STATE = {
    "w1": 36, "w2": 36,
    "h1": 36, "h2": 36,
    "br1": 8, "br2": 8,
    "space": 10,
    "mood": 0,
    "position": 0,
    "curiosity": True,
    "hFlicker": False,
    "hAmp": 0,
    "vFlicker": False,
    "vAmp": 0,
    "animation": 0
}

def _send():
    payload = json.dumps(STATE)
    print("Publishing:", payload)
    client.publish(TOPIC, payload)


# ================= TOOL =================
def eyes_control(
    w1: int | None = None,
    w2: int | None = None,
    h1: int | None = None,
    h2: int | None = None,
    br1: int | None = None,
    br2: int | None = None,
    space: int | None = None,

    mood: int | None = None,
    position: int | None = None,

    curiosity: bool | None = None,

    hFlicker: bool | None = None,
    hAmp: int | None = None,

    vFlicker: bool | None = None,
    vAmp: int | None = None,

    animation: int | None = None
) -> dict:
    """
    Control RoboEyes via MQTT.

    STRICT TYPES (VERY IMPORTANT):
    - All numeric values MUST be integers
    - All booleans MUST be true/false
    - DO NOT use strings like "big", "wide", "happy", etc.

    -----------------------
    PARAMETERS
    -----------------------

    Geometry:
    w1,w2: int (10–64)
    h1,h2: int (10–64)
    br1,br2: int (0–32)
    space: int (-20–50)

    Expression:
    mood: int
        0 = DEFAULT
        1 = TIRED OR SAD
        2 = ANGRY
        3 = HAPPY

    Direction:
    position: int
        0 = CENTER
        1 = N
        2 = NE
        3 = E
        4 = SE
        5 = S
        6 = SW
        7 = W
        8 = NW

    Behavior:
    curiosity: bool

    Effects:
    hFlicker: bool
    hAmp: int (0–10)

    vFlicker: bool
    vAmp: int (0–10)

    Animation (one-shot):
    animation: int
        0 = NONE
        1 = CONFUSED
        2 = LAUGH

    -----------------------
    RULES
    -----------------------
    - pass fields you want to change
    - Values must match types exactly
    - br ≤ min(width, height) / 2
    - animation auto-resets

    -----------------------
    VALID EXAMPLES
    -----------------------
    {"mood": 3}
    {"position": 3}
    {"w1": 50, "h1": 20}
    {"animation": 2}
    {"curiosity": true}
    """

    #update only provided values
    for key, value in locals().items():
        if key != "animation" and value is not None:
            STATE[key] = value

    #constraint safety
    STATE["br1"] = min(STATE["br1"], STATE["w1"] // 2, STATE["h1"] // 2)
    STATE["br2"] = min(STATE["br2"], STATE["w2"] // 2, STATE["h2"] // 2)

    #send state
    _send()

    #animation handling
    if animation is not None and animation != 0:
        STATE["animation"] = animation
        _send()
        time.sleep(0.3)
        STATE["animation"] = 0
        _send()

    return {"status": "ok", "state": STATE}