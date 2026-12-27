// IR360 Rev D - status LED demo / integration sketch
// Board: ESP32C3 Dev Module (ESP32-C3 SuperMini), USB CDC On Boot: Enabled
// Library: Adafruit NeoPixel (Library Manager). Optional: IRremote (set USE_IRREMOTE 1).
// Pins: GPIO10 = status LED data (through U3 SN74AHCT1G125 + R14 330R), GPIO3 = IR_RX (TSOP38438), GPIO4 = IR_TX (MOSFET gates)
//
// Serial commands (115200): s=standby r=IR receive t=IR transmit (1 s) l=learn on/off e=error b=boot d=demo loop
#define USE_IRREMOTE 1
#include "StatusLed.h"
#if USE_IRREMOTE
#define IR_RECEIVE_PIN 3
#define IR_SEND_PIN 4
#include <IRremote.hpp>
#endif

StatusLed statusLed;
bool demo = true, learning = false;
uint32_t txUntil = 0, demoT = 0;
uint8_t demoStep = 0;

void transmitFor(uint32_t ms) { statusLed.irTransmitStart(); txUntil = millis() + ms; }

void setup() {
  Serial.begin(115200);
  statusLed.begin();
#if USE_IRREMOTE
  IrReceiver.begin(IR_RECEIVE_PIN, DISABLE_LED_FEEDBACK);
  IrSender.begin();   // IRremote 4.x: uses IR_SEND_PIN
#endif
  Serial.println("IR360 Rev D status LED ready. Commands: s r t l e b d");
}

void loop() {
  statusLed.update();

  if (txUntil && (int32_t)(millis() - txUntil) >= 0) { statusLed.irTransmitEnd(); txUntil = 0; }

#if USE_IRREMOTE
  if (IrReceiver.decode()) {                 // real IR traffic drives the LED
    statusLed.irReceived();
    IrReceiver.printIRResultShort(&Serial);
    IrReceiver.resume();
  }
#endif

  if (Serial.available()) {
    char c = Serial.read(); demo = false;
    switch (c) {
      case 's': statusLed.set(LedState::Standby); break;
      case 'r': statusLed.irReceived(); break;
      case 't': transmitFor(1000); break;
      case 'l': learning = !learning; statusLed.learn(learning); break;
      case 'e': statusLed.error(); break;
      case 'b': statusLed.set(LedState::Boot); break;
      case 'd': demo = true; demoStep = 0; demoT = millis(); break;
    }
  }

  // Demo loop: the same sequence as the simulation video
  if (demo && millis() - demoT > 2500 && statusLed.get() == LedState::Standby || (demo && millis() - demoT > 9000)) {
    demoT = millis();
    switch (demoStep++ % 5) {
      case 0: statusLed.irReceived(); break;
      case 1: transmitFor(1200); break;
      case 2: statusLed.learn(true); break;
      case 3: statusLed.error(); break;
      case 4: statusLed.set(LedState::Boot); break;
    }
  }
}
