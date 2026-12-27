// StatusLed.h - IR360 Rev D status LED (one WS2812B on GPIO10 via SN74AHCT1G125)
// Non-blocking state machine: call statusLed.begin() once and statusLed.update() every loop().
#pragma once
#include <Adafruit_NeoPixel.h>
#include <math.h>

#ifndef STATUS_LED_PIN
#define STATUS_LED_PIN 10        // GPIO10: not a strapping pin (2/8/9), not UART0 (20/21), not USB (18/19)
#endif
#ifndef STATUS_LED_MAX_BRIGHTNESS
#define STATUS_LED_MAX_BRIGHTNESS 64   // 0-255 cap: 64 = 25 %, ~15 mA full white instead of ~60 mA
#endif

enum class LedState : uint8_t { Boot, Standby, IrReceive, IrTransmit, Learn, Error };

class StatusLed {
public:
  StatusLed() : px(1, STATUS_LED_PIN, NEO_GRB + NEO_KHZ800) {}

  void begin() { px.begin(); px.clear(); px.show(); set(LedState::Boot); }

  // Event helpers for the IR code
  void irReceived()      { set(LedState::IrReceive); }               // one cyan ripple, then back to standby
  void irTransmitStart() { set(LedState::IrTransmit); txActive = true; }
  void irTransmitEnd()   { txActive = false; txEndMs = millis(); }
  void learn(bool on)    { set(on ? LedState::Learn : LedState::Standby); }
  void error()           { set(LedState::Error); }

  void set(LedState s) { state = s; t0 = millis(); }
  LedState get() const { return state; }

  void update() {
    uint32_t now = millis();
    if (now - lastFrame < 10) return;          // 100 fps is plenty
    lastFrame = now;
    float t = (now - t0) / 1000.0f;            // seconds in the current state
    float r = 0, g = 0, b = 0;
    switch (state) {
      case LedState::Boot: {                    // 1.2 s hue sweep, white flash, fade into standby
        if (t < 1.2f)      { hsv(t / 1.2f * 360.0f, 1, ease(t / 1.2f), r, g, b); }
        else if (t < 1.5f) { float k = 1 - (t - 1.2f) / 0.3f; r = g = b = k; }
        else set(LedState::Standby);
        break; }
      case LedState::Standby: {                 // 4 s breathing, raised-cosine + gamma, never fully off
        float s = 0.5f - 0.5f * cosf(2 * PI * t / 4.0f);
        float v = 0.03f + 0.97f * gamma(s) * 0.6f;
        r = 0.08f * v; g = 0.35f * v; b = 1.0f * v;
        break; }
      case LedState::IrReceive: {               // cyan blip + a smaller echo (ripple), 0.6 s
        float v = blip(t, 0.0f, 0.18f) + 0.45f * blip(t, 0.22f, 0.22f);
        r = 0; g = v; b = v;
        if (t > 0.6f) set(LedState::Standby);
        break; }
      case LedState::IrTransmit: {              // orange/red burst: 12.5 Hz chase between orange and red while sending
        float ph = fmodf(t * 12.5f, 1.0f);
        float v = 0.55f + 0.45f * (ph < 0.5f ? 1 : 0);
        float mix = 0.5f + 0.5f * sinf(2 * PI * t * 3.0f);
        r = v; g = v * (0.10f + 0.35f * mix); b = 0;
        if (!txActive) {                        // 250 ms fade-out after the last frame
          float k = 1 - (now - txEndMs) / 250.0f;
          if (k <= 0) set(LedState::Standby); else { r *= k; g *= k; }
        }
        break; }
      case LedState::Learn: {                   // purple heartbeat (lub-dub) every 1.2 s, waiting for a code
        float p = fmodf(t, 1.2f);
        float v = 0.12f + 0.88f * (blip(p, 0.0f, 0.12f) + 0.7f * blip(p, 0.22f, 0.14f));
        r = 0.6f * v; g = 0; b = 1.0f * v;
        break; }
      case LedState::Error: {                   // three red blinks, 0.8 s pause, repeat
        float p = fmodf(t, 1.7f);
        r = (p < 0.9f && fmodf(p, 0.3f) < 0.15f) ? 1.0f : 0.0f;
        break; }
    }
    write(r, g, b);
  }

  // Same curves as the simulation (sim_status_led.py) so the videos match the device
  static float gamma(float x) { return powf(constrain(x, 0.0f, 1.0f), 2.2f); }
  static float ease(float x)  { return 0.5f - 0.5f * cosf(PI * constrain(x, 0.0f, 1.0f)); }
  static float blip(float t, float start, float decay) {   // 25 ms attack, exponential decay
    float d = t - start; if (d < 0) return 0;
    if (d < 0.025f) return d / 0.025f;
    return expf(-(d - 0.025f) / (decay / 3.0f));
  }

private:
  Adafruit_NeoPixel px;
  LedState state = LedState::Boot;
  uint32_t t0 = 0, lastFrame = 0, txEndMs = 0;
  bool txActive = false;

  static void hsv(float h, float s, float v, float &r, float &g, float &b) {
    float c = v * s, x = c * (1 - fabsf(fmodf(h / 60.0f, 2) - 1)), m = v - c;
    int i = (int)(h / 60.0f) % 6;
    float rr[6] = {c, x, 0, 0, x, c}, gg[6] = {x, c, c, x, 0, 0}, bb[6] = {0, 0, x, c, c, x};
    r = rr[i] + m; g = gg[i] + m; b = bb[i] + m;
  }
  void write(float r, float g, float b) {
    const float k = STATUS_LED_MAX_BRIGHTNESS;   // hard brightness/current cap
    px.setPixelColor(0, px.Color((uint8_t)(constrain(r, 0.0f, 1.0f) * k + 0.5f),
                                 (uint8_t)(constrain(g, 0.0f, 1.0f) * k + 0.5f),
                                 (uint8_t)(constrain(b, 0.0f, 1.0f) * k + 0.5f)));
    px.show();
  }
};
