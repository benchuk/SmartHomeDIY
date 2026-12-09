// IR360 simulator diagnostic. Demo NEC commands are NOT Electra AC codes.
// GPIO3/4 match the carrier; GPIO0/1/10 are simulation-only controls/indicators.
#include <Arduino.h>
#define DECODE_NEC
#define IR_RECEIVE_PIN 3
#define IR_SEND_PIN 4
#define NO_LED_FEEDBACK_CODE
#define IR_SEND_DUTY_CYCLE_PERCENT 33
#include <IRremote.hpp>

constexpr uint8_t ACTIVITY_PIN = 10;
constexpr uint8_t SEND_BUTTON = 0;
constexpr uint8_t REPLAY_BUTTON = 1;
constexpr uint32_t MIN_TX_INTERVAL_MS = 350;
constexpr uint32_t MAX_TX_DURATION_US = 120000;
constexpr uint16_t DEMO_ADDRESS = 0x42;

bool requestedPower = false;
uint8_t requestedTemperature = 24;
bool captured = false;
uint16_t capturedAddress = 0;
uint8_t capturedCommand = 0;
uint32_t rxCount = 0;
uint32_t txCount = 0;
uint32_t rejectedCount = 0;
uint32_t lastTxEnd = 0;
bool haveTransmitted = false;
uint32_t indicatorUntil = 0;
String serialLine;
bool serialOverflow = false;

struct Button {
  uint8_t pin;
  explicit Button(uint8_t inputPin) : pin(inputPin) {}
  bool raw = true;
  bool stable = true;
  uint32_t changedAt = 0;
  bool pressed() {
    bool now = digitalRead(pin);
    if (now != raw) { raw = now; changedAt = millis(); }
    if (now != stable && millis() - changedAt >= 35) {
      stable = now;
      return !stable;
    }
    return false;
  }
};
Button sendButton{SEND_BUTTON};
Button replayButton{REPLAY_BUTTON};

void printStatus() {
  Serial.printf("STATUS requestedPower=%s temperature=%u rx=%lu tx=%lu rejected=%lu captured=%s txIdle=%s\n",
                requestedPower ? "ON" : "OFF", requestedTemperature,
                (unsigned long)rxCount, (unsigned long)txCount,
                (unsigned long)rejectedCount, captured ? "YES" : "NO",
                digitalRead(IR_SEND_PIN) == LOW ? "YES" : "NO");
}

bool transmit(uint16_t address, uint8_t command, const char *source) {
  if (haveTransmitted && millis() - lastTxEnd < MIN_TX_INTERVAL_MS) {
    ++rejectedCount;
    Serial.println("REJECT cooldown: wait 350ms after previous transmission");
    return false;
  }
  // Only a single fixed-size NEC frame is permitted; no unbounded repeats/raw send.
  IrReceiver.stop();
  digitalWrite(ACTIVITY_PIN, HIGH);
  Serial.printf("TX_BEGIN source=%s address=0x%04X command=0x%02X carrierHz=38000 duty=33 repeats=0\n", source, address, command);
  uint32_t start = micros();
  IrSender.sendNEC(address, command, 0);
  digitalWrite(IR_SEND_PIN, LOW);
  uint32_t duration = micros() - start;
  lastTxEnd = millis();
  haveTransmitted = true;
  indicatorUntil = lastTxEnd + 180;
  IrReceiver.start();
  ++txCount;
  Serial.printf("TX_END durationUs=%lu idle=LOW\n", (unsigned long)duration);
  if (duration > MAX_TX_DURATION_US) Serial.println("FAIL TX exceeded expected NEC frame duration");
  return true;
}

void setPower(bool enabled) {
  if (transmit(DEMO_ADDRESS, enabled ? 0x11 : 0x10, "DEMO_POWER")) {
    requestedPower = enabled;
    printStatus();
  }
}

void setTemperature(int value) {
  if (value < 16 || value > 30) {
    ++rejectedCount;
    Serial.println("REJECT temperature must be an integer 16..30");
    return;
  }
  if (transmit(DEMO_ADDRESS, 0x40 + value - 16, "DEMO_TEMPERATURE")) {
    requestedTemperature = value;
    printStatus();
  }
}

void replay() {
  if (!captured) {
    ++rejectedCount;
    Serial.println("REJECT no captured NEC frame; click a remote button first");
    return;
  }
  transmit(capturedAddress, capturedCommand, "REPLAY");
}

void help() {
  Serial.println("COMMANDS: status | on | off | temp 16..30 | plus | minus | tx | replay | clear | help");
  Serial.println("REMOTE: click any key to capture NEC; REPLAY button retransmits the last captured frame.");
  Serial.println("BUTTONS: green=send demo frame; blue=replay captured frame.");
  Serial.println("LIMITS: requested state is local intent, not an acknowledgement from an AC.");
}

void command(String line) {
  line.trim();
  line.toLowerCase();
  if (line == "status") printStatus();
  else if (line == "help") help();
  else if (line == "on") setPower(true);
  else if (line == "off") setPower(false);
  else if (line == "plus") setTemperature(requestedTemperature + 1);
  else if (line == "minus") setTemperature(requestedTemperature - 1);
  else if (line == "tx") transmit(DEMO_ADDRESS, 0x55, "DEMO_TEST");
  else if (line == "replay") replay();
  else if (line == "clear") { captured = false; Serial.println("CAPTURE cleared"); }
  else if (line.startsWith("temp ")) {
    String value = line.substring(5);
    value.trim();
    bool numeric = value.length() > 0 && value.length() <= 2;
    for (size_t i = 0; i < value.length(); ++i) numeric &= value[i] >= '0' && value[i] <= '9';
    if (!numeric) {
      ++rejectedCount;
      Serial.println("REJECT temperature must be an integer 16..30");
    } else setTemperature(value.toInt());
  } else if (line.length()) {
    ++rejectedCount;
    Serial.println("REJECT unknown command; enter help");
  }
}

void setup() {
  digitalWrite(IR_SEND_PIN, LOW);
  pinMode(IR_SEND_PIN, OUTPUT);
  pinMode(ACTIVITY_PIN, OUTPUT);
  digitalWrite(ACTIVITY_PIN, LOW);
  pinMode(SEND_BUTTON, INPUT_PULLUP);
  pinMode(REPLAY_BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
  delay(250);
  IrSender.begin();
  IrReceiver.begin(IR_RECEIVE_PIN, DISABLE_LED_FEEDBACK);
  digitalWrite(IR_SEND_PIN, LOW);
  serialLine.reserve(80);
  Serial.println("IR360 SIM READY rx=GPIO3 tx=GPIO4");
  Serial.println("PROFILE: DEMO_NEC_ONLY - not Electra or another real AC protocol");
  Serial.println("Eight amber LEDs show common activity; they do not model MOSFET current or IR optics.");
  help();
  printStatus();
}

void loop() {
  if (IrReceiver.decode()) {
    auto data = IrReceiver.decodedIRData;
    IrReceiver.resume();
    if (data.flags & IRDATA_FLAGS_IS_REPEAT) {
      Serial.println("RX repeat ignored");
    } else if (data.protocol == NEC && !(data.flags & IRDATA_FLAGS_PARITY_FAILED)) {
      capturedAddress = data.address;
      capturedCommand = data.command;
      captured = true;
      ++rxCount;
      Serial.printf("RX protocol=NEC address=0x%04X command=0x%02X captured=YES\n", capturedAddress, capturedCommand);
    } else {
      Serial.println("RX ignored unsupported or invalid frame");
    }
  }
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\r') continue;
    if (ch == '\n') {
      if (serialOverflow) { ++rejectedCount; Serial.println("REJECT command too long"); }
      else command(serialLine);
      serialLine = "";
      serialOverflow = false;
    } else if (serialLine.length() < 79 && !serialOverflow) serialLine += ch;
    else serialOverflow = true;
  }
  if (sendButton.pressed()) transmit(DEMO_ADDRESS, 0x55, "BUTTON");
  if (replayButton.pressed()) replay();
  if (digitalRead(ACTIVITY_PIN) && (int32_t)(millis() - indicatorUntil) >= 0) digitalWrite(ACTIVITY_PIN, LOW);
  delay(1);
}
