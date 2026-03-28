#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

#include <SPI.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SH110X.h>
#include <FluxGarage_RoboEyes.h>

// ========== WIFI ==========
const char* ssid = "Depression";
const char* password = "kiminonamaiwajojodesu";

// ========== MQTT ==========
const char* mqtt_server = "10.131.178.33";
const char* topic = "robot/eyes/control";

WiFiClient espClient;
PubSubClient client(espClient);

// ========== DISPLAY ==========
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1

Adafruit_SH1106G display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);
RoboEyes<Adafruit_SH1106G> roboEyes(display);

// ========== STATE ==========
int lastAnimation = 0;

// ========== CONTROL ==========
void controlEyes(JsonDocument& doc) {
  int w1 = doc["w1"] | 36;
  int w2 = doc["w2"] | 36;
  int h1 = doc["h1"] | 36;
  int h2 = doc["h2"] | 36;
  int br1 = doc["br1"] | 8;
  int br2 = doc["br2"] | 8;
  int space = doc["space"] | 10;

  int mood = doc["mood"] | 0;
  int position = doc["position"] | 0;

  bool curiosity = doc["curiosity"] | true;

  bool hFlicker = doc["hFlicker"] | false;
  int hAmp = doc["hAmp"] | 0;

  bool vFlicker = doc["vFlicker"] | false;
  int vAmp = doc["vAmp"] | 0;

  // apply
  roboEyes.setWidth(w1, w2);
  roboEyes.setHeight(h1, h2);
  roboEyes.setBorderradius(br1, br2);
  roboEyes.setSpacebetween(space);

  roboEyes.setMood(mood);
  roboEyes.setPosition(position);

  roboEyes.setCuriosity(curiosity ? ON : OFF);

  roboEyes.setHFlicker(hFlicker ? ON : OFF, hAmp);
  roboEyes.setVFlicker(vFlicker ? ON : OFF, vAmp);
}

// ========== MQTT CALLBACK ==========
void callback(char* topic, byte* payload, unsigned int length) {
  StaticJsonDocument<512> doc;

  DeserializationError error = deserializeJson(doc, payload, length);
  if (error) {
    Serial.println("JSON error");
    return;
  }

  Serial.println("Message received");

  // 🔥 Apply state
  controlEyes(doc);

  // 🔥 Handle animation separately
  int animation = doc["animation"] | 0;

  if (animation != lastAnimation) {
    if (animation == 1) roboEyes.anim_confused();
    if (animation == 2) roboEyes.anim_laugh();

    lastAnimation = animation;
  }
}

// ========== WIFI ==========
void setup_wifi() {
  Serial.print("Connecting WiFi...");
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected");
  Serial.println(WiFi.localIP());
}

// ========== MQTT ==========
void reconnect() {
  while (!client.connected()) {
    Serial.print("Connecting MQTT...");
    if (client.connect("ESP32Client")) {
      Serial.println("connected");
      client.subscribe(topic);
    } else {
      Serial.print("failed rc=");
      Serial.println(client.state());
      delay(2000);
    }
  }
}

// ========== SETUP ==========
void setup() {
  Serial.begin(115200);

  Wire.begin(21, 22);

  if (!display.begin(0x3C, true)) {
    Serial.println("OLED failed");
    while (1);
  }

  roboEyes.begin(SCREEN_WIDTH, SCREEN_HEIGHT, 100);
  roboEyes.setAutoblinker(ON, 3, 2);
  roboEyes.setIdleMode(ON, 2, 2);

  setup_wifi();

  client.setServer(mqtt_server, 1883);
  client.setCallback(callback);
}

// ========== LOOP ==========
void loop() {
  if (!client.connected()) {
    reconnect();
  }

  client.loop();
  roboEyes.update();
}