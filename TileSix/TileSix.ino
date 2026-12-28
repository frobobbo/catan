// ESP32-C3 SuperMini and 240x240 GC9A01A SPI display.
// Enable "USB CDC On Boot". Connect display VCC and BL to 3V3, GND to GND.
#include <SPI.h>
#include <Adafruit_GC9A01A.h>
#include <Fonts/FreeSansBold24pt7b.h>

constexpr int lcdClock = 4, lcdData = 6, lcdSelect = 7;
constexpr int lcdCommand = 3, lcdReset = 1;
constexpr int seamRx = 20, testTx = 21;
Adafruit_GC9A01A display(&SPI, lcdCommand, lcdSelect, lcdReset);
bool highlighted = false;

void drawTile() {
  display.fillScreen(highlighted ? GC9A01A_DARKGREEN : GC9A01A_BLACK);
  int16_t left, top;
  uint16_t width, height;
  display.getTextBounds("6", 0, 0, &left, &top, &width, &height);
  display.setCursor((display.width() - width) / 2 - left,
                    (display.height() - height) / 2 - top);
  display.print('6');
}

void setup() {
  Serial.begin(115200);
  pinMode(seamRx, INPUT_PULLUP);  // Keep the disconnected seam idle high.
  Serial1.begin(9600, SERIAL_8N1, seamRx, testTx);
  SPI.begin(lcdClock, -1, lcdData, lcdSelect);
  display.begin(16000000);
  display.setFont(&FreeSansBold24pt7b);
  display.setTextSize(3);
  display.setTextColor(GC9A01A_WHITE);
  display.setTextWrap(false);
  drawTile();
}

void showRoll(int command) {
  const bool nextHighlight = (command == '6');
  if (highlighted != nextHighlight) {
    highlighted = nextHighlight;
    drawTile();
  }
  Serial.println(highlighted ? "6: green" : "6: normal");
}

void loop() {
  // USB "t6" or "t8" transmits the digit on GPIO21 for a one-board seam test.
  // Only a digit received back on GPIO20 changes the display in that test.
  static bool transmitNext = false;
  if (Serial.available()) {
    const int command = Serial.read();
    if (command == '6' || command == '8') {
      if (transmitNext) {
        Serial1.write(command);
      } else {
        showRoll(command);
      }
    }
    transmitNext = (command == 't');
  }
  if (Serial1.available()) {
    const int command = Serial1.read();
    if (command == '6' || command == '8') {
      Serial.print("Seam RX: ");
      showRoll(command);
    }
  }
}
