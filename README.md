<div align="center">

```
███████╗███████╗████████╗ █████╗ 
╚══███╔╝██╔════╝╚══██╔══╝██╔══██╗
  ███╔╝ █████╗     ██║   ███████║
 ███╔╝  ██╔══╝     ██║   ██╔══██║
███████╗███████╗   ██║   ██║  ██║
╚══════╝╚══════╝   ╚═╝   ╚═╝  ╚═╝
```

# 🤖 Zeta

**A conversational robot pet with expressive animated eyes — powered by a local LLM, MQTT, and an ESP32 OLED display.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-black?style=for-the-badge)](https://ollama.com)
[![ESP32](https://img.shields.io/badge/ESP32-Arduino-E7352C?style=for-the-badge&logo=arduino&logoColor=white)](https://arduino.cc)
[![MQTT](https://img.shields.io/badge/MQTT-Mosquitto-660066?style=for-the-badge)](https://mosquitto.org)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue?style=for-the-badge)](https://www.gnu.org/licenses/gpl-3.0)

</div>

---

## ✨ What Is This?

Zeta is a robot pet that **listens to you and reacts emotionally** — not with words alone, but with expressive, animated eyes on a physical OLED display.

You type something. A local LLM (Mistral Nemo 12B via Ollama) reads it, decides what emotion fits, and fires off eye control commands over MQTT to an ESP32. The ESP32 renders smooth, animated eyes on an SH1106 OLED using the FluxGarage RoboEyes library.

No cloud. No API keys. Fully local. Fully weird.

```
You type "I'm sad today"
        │
        ▼
 Ollama (Mistral Nemo 12B)
 — funny robot pet persona —
 — decides: tired/sad mood, droopy eyes —
        │
        ▼ eyes_control(mood=1, h1=20, h2=20)
 Python MQTT Publisher
        │
        ▼ JSON payload → topic: robot/eyes/control
 Mosquitto Broker (Windows / local network)
        │
        ▼
 ESP32 (WiFi subscriber)
        │
        ▼
 SH1106 128×64 OLED
 😔 sad droopy eyes rendered
```

---

## 🗂️ Project Structure

```
zeta/
│
├── 📄 main.py              # LLM chat loop + tool calling
├── 📄 tools.py             # eyes_control() — the MQTT publisher
├── 📄 .env                 # Your local config (not committed)
├── 📄 requirements.txt     # Python dependencies
│
└── 📁 esp32/
    └── 📄 roboeyes.ino     # Arduino sketch for the ESP32
```

---

## 🧰 Hardware Requirements

| Component | Details |
|-----------|---------|
| **ESP32** | Any standard ESP32 dev board |
| **OLED Display** | SH1106 128×64, I2C interface |
| **Wiring** | SDA → GPIO 21, SCL → GPIO 22 |
| **I2C Address** | `0x3C` (default for most SH1106 modules) |
| **Power** | USB via PC or 3.3V regulated supply |

> ⚠️ **SSD1306 users:** The code uses `Adafruit_SH1106G`. If your display is an SSD1306, swap the library and constructor — the rest of the code stays the same.

---

## 💻 Software Requirements

### On your PC

| Tool | Purpose |
|------|---------|
| **Python 3.10+** | Runs the chat loop |
| **Ollama** | Serves the local LLM |
| **Mosquitto** | MQTT broker on your local network |
| **Mistral Nemo 12B** | The LLM model (`mistral-nemo:12b`) |

### On the ESP32 (Arduino libraries)

| Library | Install via |
|---------|------------|
| `Adafruit GFX` | Arduino Library Manager |
| `Adafruit SH110X` | Arduino Library Manager |
| `PubSubClient` | Arduino Library Manager |
| `ArduinoJson` | Arduino Library Manager |
| `FluxGarage_RoboEyes` | [GitHub](https://github.com/FluxGarage/RoboEyes) → manual install |

---

## ⚙️ Setup Guide

### Step 1 — Install Ollama & Pull the Model

```bash
# Install Ollama from https://ollama.com
ollama pull mistral-nemo:12b
```

> **Want a different model?** See [Customization](#-customization) below.

---

### Step 2 — Install Mosquitto MQTT Broker

Download from [mosquitto.org](https://mosquitto.org/download/) and install.

Create or edit `mosquitto.conf`:

```conf
listener 1883
allow_anonymous true
```

Start the broker:

```bash
mosquitto -c C:\mosquitto\mosquitto.conf -v
```

> Make sure your firewall allows port **1883** so the ESP32 can reach it.

---

### Step 3 — Configure Python Environment

```bash
git clone https://github.com/ycxzml/zeta.git
cd zeta

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

pip install -r requirements.txt
```

Create your `.env` file:

```env
# .env

# MQTT broker IP (your PC's local IP address)
BROKER_IP=YOUR_PC_IP
PORT=1883
TOPIC=robot/eyes/control

# Tools to load (comma-separated function names from tools.py)
OLLAMA_TOOLS=eyes_control
```

> 💡 Find your PC's local IP with `ipconfig` (Windows) or `ip a` (Linux).

---

### Step 4 — Flash the ESP32

1. Open `esp32/roboeyes.ino` in Arduino IDE
2. Edit the WiFi credentials:

```cpp
const char* ssid     = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";
```

3. Edit the MQTT broker IP to match your PC:

```cpp
const char* mqtt_server = "YOUR_PC_IP"; // ← your PC's local IP
```

4. Select your board: **ESP32 Dev Module**
5. Flash and open Serial Monitor at `115200` baud to verify connection

---

### Step 5 — Run It

```bash
python main.py
```

You'll see a `>>>` prompt. Type anything and watch your robot react.

```
>>> I'm really excited today!
[TOOL] eyes_control {"mood": 3, "animation": 2, "w1": 48, "w2": 48}
*Beep boop!* OH WOW, YOU'RE EXCITED?! *wiggles aggressively* THIS UNIT IS ALSO VERY EXCITE!! 🎉
```

---

## 🎛️ Eye Control Parameters — Full Reference

All parameters are sent as a single JSON payload over MQTT. The LLM decides which ones to set — you can also call `eyes_control()` directly from Python for testing.

### Geometry

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `w1` | int | 10–64 | Width of left eye |
| `w2` | int | 10–64 | Width of right eye |
| `h1` | int | 10–64 | Height of left eye |
| `h2` | int | 10–64 | Height of right eye |
| `br1` | int | 0–32 | Border radius of left eye |
| `br2` | int | 0–32 | Border radius of right eye |
| `space` | int | -20–50 | Space between eyes (negative = overlapping) |

> ⚠️ **Constraint:** `br` is automatically clamped to `min(width, height) / 2`

### Expression (Mood)

| Value | Mood |
|-------|------|
| `0` | DEFAULT — neutral |
| `1` | TIRED / SAD — drooping upper lids |
| `2` | ANGRY — slanted inward |
| `3` | HAPPY — curved upward |

### Gaze Direction

| Value | Direction | Value | Direction |
|-------|-----------|-------|-----------|
| `0` | CENTER | `5` | SOUTH |
| `1` | NORTH | `6` | SOUTH-WEST |
| `2` | NORTH-EAST | `7` | WEST |
| `3` | EAST | `8` | NORTH-WEST |
| `4` | SOUTH-EAST | | |

### Effects

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `curiosity` | bool | — | One eye larger than other when looking sideways |
| `hFlicker` | bool | — | Enable horizontal flickering |
| `hAmp` | int | 0–10 | Horizontal flicker amplitude |
| `vFlicker` | bool | — | Enable vertical flickering |
| `vAmp` | int | 0–10 | Vertical flicker amplitude |

### One-Shot Animations

| Value | Animation |
|-------|-----------|
| `0` | NONE |
| `1` | CONFUSED — eyes spin/wobble |
| `2` | LAUGH — squinting bounce |

> Animations auto-reset to `0` after triggering so they can be re-triggered later.

### Always-On Behaviors (set in ESP32 firmware)

These are hardcoded in `setup()` and run automatically — no MQTT command needed:

| Behavior | Setting |
|----------|---------|
| **Auto-blink** | Every ~3 seconds, variance ±2s |
| **Idle wander** | Eyes drift naturally when idle |

---

## 🔧 Customization

### Change the LLM Model

Edit `main.py`:

```python
MODEL = "mistral-nemo:12b"   # ← swap for any Ollama model
```

Any Ollama model with tool-calling support works. Recommended alternatives:

| Model | Notes |
|-------|-------|
| `llama3.1:8b` | Lighter, faster |
| `qwen2.5:14b` | Stronger tool calling |
| `mistral-nemo:12b` | Default — good balance |

> Check tool-calling support at [ollama.com/library](https://ollama.com/library)

---

### Change the Robot's Personality

Edit the system prompt in `main.py`:

```python
messages = [
    {
        "role": "system",
        "content": (
            "You are a friendly robot who talks in a funny way..."
            # ↑ change this to anything you want
        )
    }
]
```

Ideas: a stoic robot butler, an anxious robot, a dramatic theater robot, etc.

---

### Add More Tools

Create a new function in `tools.py` with a detailed docstring (the LLM reads this as the tool spec), then add its name to `.env`:

```python
# tools.py
def play_sound(sound_id: int) -> dict:
    """
    Play a sound on the robot.
    sound_id: int
        1 = beep
        2 = bloop
        3 = sad trombone
    """
    # your implementation here
    return {"status": "ok"}
```

```env
OLLAMA_TOOLS=eyes_control,play_sound
```

---

### Change the MQTT Topic

Update in both places:

```env
# .env
TOPIC=robot/eyes/control
```

```cpp
// roboeyes.ino
const char* topic = "robot/eyes/control";
```

---

### Use a Different Display

The project uses `Adafruit_SH1106G` for the SH1106. To swap displays:

**For SSD1306:**
```cpp
// Replace:
#include <Adafruit_SH110X.h>
Adafruit_SH1106G display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// With:
#include <Adafruit_SSD1306.h>
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);
```

Then update the RoboEyes template type:
```cpp
RoboEyes<Adafruit_SSD1306> roboEyes(display);
```

---

### Adjust Auto-Blink and Idle

In `roboeyes.ino`, inside `setup()`:

```cpp
roboEyes.setAutoblinker(ON, 3, 2);   // ON, interval (sec), variance (sec)
roboEyes.setIdleMode(ON, 2, 2);      // ON, interval (sec), variance (sec)
```

Set the first argument to `OFF` to disable either behavior.

---

## 🐛 Troubleshooting

**ESP32 won't connect to WiFi**
- Double-check SSID and password in the `.ino` file
- Ensure the ESP32 and PC are on the same network

**ESP32 connects to WiFi but not MQTT**
- Confirm Mosquitto is running and listening on port 1883
- Check your firewall — allow inbound connections on port 1883
- Verify `mqtt_server` in the `.ino` matches your PC's local IP

**Eyes don't move / no MQTT messages received**
- Check the `BROKER_IP` in `.env` matches your PC's IP
- Confirm the topic in `.env` and `roboeyes.ino` are identical
- Use `mosquitto_sub -t robot/eyes/control -v` to monitor live messages

**LLM doesn't call the tool**
- Not all models support tool calling reliably — try `qwen2.5:14b`
- Make sure `OLLAMA_TOOLS=eyes_control` is set in `.env`
- Try prompting more explicitly: "react with your eyes to what I say"

**`br` values cause display glitches**
- This is automatically clamped in `tools.py` — if it still glitches, manually reduce `br1`/`br2` values

**JSON error on ESP32 Serial Monitor**
- The payload may exceed 512 bytes — increase `StaticJsonDocument<512>` to `<1024>`

---

## 📡 MQTT Payload Format

For debugging or manual control, you can publish directly:

```bash
mosquitto_pub -t robot/eyes/control -m '{"mood": 3, "animation": 2}'
```

Full example payload:

```json
{
  "w1": 40, "w2": 40,
  "h1": 36, "h2": 36,
  "br1": 8,  "br2": 8,
  "space": 10,
  "mood": 3,
  "position": 3,
  "curiosity": true,
  "hFlicker": false, "hAmp": 0,
  "vFlicker": false, "vAmp": 0,
  "animation": 2
}
```

---

## 📦 Dependencies

### Python (`requirements.txt`)
Key packages:
- `ollama` — Ollama Python client
- `paho-mqtt` — MQTT publisher
- `python-dotenv` — `.env` config loading

### Arduino Libraries
- `Adafruit GFX` + `Adafruit SH110X` — display driver
- `PubSubClient` — MQTT client
- `ArduinoJson` — JSON parsing
- `FluxGarage_RoboEyes` — animated eye rendering

---

## 🪪 License

This project is licensed under the **GNU General Public License v3.0** — see [LICENSE](./LICENSE) for full terms.

**Why GPL v3?** The ESP32 firmware directly links against [FluxGarage RoboEyes](https://github.com/FluxGarage/RoboEyes), which is GPL v3. Under copyleft rules, any project that incorporates GPL v3 code must also be distributed under GPL v3. The Python side (which has no dependency on RoboEyes) is compatible with GPL v3 and is included under the same license for simplicity.

**What this means for you:**
- ✅ Use it, modify it, build on it freely
- ✅ Use it for personal and commercial projects
- ⚠️ If you distribute a modified version publicly, you must release your source code under GPL v3 as well

---

<div align="center">

*Built with too much free time, a pile of components, and an inexplicable need to make a robot feel feelings.*

**[@ycxzml](https://github.com/ycxzml)**

</div>