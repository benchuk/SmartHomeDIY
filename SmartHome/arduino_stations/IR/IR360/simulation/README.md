# IR360 ESP32-C3 simulator

This project runs real ESP32-C3 Arduino diagnostic firmware in Wokwi. It exercises
receive on GPIO3, transmit on GPIO4, NEC capture/replay, bounded single-frame sends,
temperature input validation and common activity indication for eight emitters.
It uses an ESP32-C3-DevKitM-1 simulation in place of the SuperMini. GPIO numbers
match the carrier, but the board drawing and extra test controls are simulator fixtures.

**Demo NEC only.** Generated power/temperature frames are a synthetic diagnostic
profile, not Electra AC commands. The displayed/logged state is requested intent,
not confirmation from an AC. This simulator does not model the MOSFETs, LED current,
optical coverage, enclosure, thermal behavior or Wi-Fi/RF performance. No Wi-Fi
connection is needed for this first diagnostic version.

## One-click launch on this Mac

Run `python3 run_simulator.py` from this folder. It uses pinned Playwright CLI 0.1.22
to open a fresh dedicated browser, load the local files and start compilation.
Internet access and Node/npm are required. It does not save or publish a cloud project.

## Run in the browser

1. Open https://wokwi.com/projects/new/esp32-c3 .
2. Replace `sketch.ino` and `diagram.json` with the files in this folder.
3. In Library Manager add **IRremote**, then replace `libraries.txt` with this
   folder's pinned `IRremote@4.4.1` line.
4. Press the green Start button. The serial monitor should print `IR360 SIM READY`.
5. Click a remote key, then press the blue **REPLAY** button. The log shows the
   captured address/command and a bounded retransmission.
6. Press the green **SEND DEMO** button to transmit a fixed test frame.

The browser draft used during development is unsaved. Do not reload that draft if
you want to retain its edits. The local source/package is the durable copy; no public
Wokwi project is required. Saving/sharing a cloud project is a separate user action.

## Serial commands

Send each command as a line in the Wokwi serial monitor at 115200 baud:

| Command | Expected behavior |
|---|---|
| `status` | Requested power/temperature, RX/TX/reject counts, captured flag, TX idle |
| `tx` | Send one demo NEC frame, address 0x0042 / command 0x55 |
| `on` / `off` | Send synthetic power frame and update requested state |
| `temp 26` | Send synthetic temperature frame; valid integer range 16..30 |
| `plus` / `minus` | Change requested temperature by one within range |
| `replay` | Send the last valid captured NEC address/command, or reject if none |
| `clear` | Clear capture without transmitting |
| `help` | List commands and limits |

The eight amber LEDs indicate shared transmission activity on simulator-only GPIO10.
They stay on briefly after a frame so the event is visible. These LEDs and their
10k resistors are UI indicators, not the production LED circuit. GPIO0/1 are
active-low simulator-only buttons. All eight real emitters share one TX signal;
this design cannot select them independently.

## Verified behavior

The diagnostic was compiled locally and run in the Wokwi web simulator. Browser tests
covered power commands, temperature limits, malformed input, rate limiting, remote
capture, replay and both buttons. The recorded GPIO waveform was independently decoded:
seven complete NEC frames, approximately 37.99 kHz carrier and 32.81% duty.

In the first fresh simulation, GPIO4 read HIGH until firmware configured it, about
180 ms after reset; a later restarted simulation started LOW. The diagram does not model the real MOSFET gate pulldowns.
This is NOT evidence of safe physical power-up behavior: verify the gate/output on
real hardware, including reset and boot, before calling the hardware test passed.
The output is LOW after sketch setup and after each transmission.

## Waveform check

The logic analyzer records:

- D0: GPIO4 TX carrier/envelope.
- D1: GPIO3 demodulated remote input.
- D2: activity indicator.

Stop the simulation to download its VCD recording. The recorded development test
is in `evidence/ir360-waveform.vcd`; `scripts/analyze_waveform.py` decodes that
specific seven-frame smoke-test sequence independently. Check D0 idle is low, the carrier
is approximately 38 kHz / one-third duty during marks, and the NEC envelope contains
one complete bounded frame. D1 is demodulated: it does not contain the 38 kHz carrier.
A received remote command and a TX waveform prove digital paths, not optical reception
of the emitted signal. There is no optical loopback or simulated AC acknowledgement.

## Build locally / optional Wokwi CLI

The local build is pinned to PlatformIO espressif32 6.12.0 (Arduino ESP32 2.0.17)
and IRremote 4.4.1. The web compiler may use a different Arduino core; its build is
verified separately when run. The shared `sketch.ino` is included by `src/main.cpp`
so the browser and local builds use one source.

```sh
python3 -m venv .venv
.venv/bin/pip install platformio==6.2.0
.venv/bin/pio run
```

`wokwi.toml` points to the locally built firmware and ELF. Wokwi CLI/VS Code may
require the user's account/token/license. Do not put tokens into source control.
The CLI scenario is provided but was not executed without a Wokwi CLI token. It can run with `wokwi-cli . --scenario scenarios/smoke.yaml` when
that access is available. Browser-based verification does not require a CLI token.

Official references:
https://docs.wokwi.com/guides/esp32
https://docs.wokwi.com/parts/wokwi-ir-receiver
https://docs.wokwi.com/parts/wokwi-ir-remote
https://docs.wokwi.com/wokwi-ci/automation-scenarios
https://github.com/Arduino-IRremote/Arduino-IRremote

Do not flash this simulation fixture onto the assembled carrier as production firmware.
A hardware test build must explicitly review the extra GPIOs, actual AC protocol,
boot/reset behavior, power budget and measurement plan first.

Browser automation can be repeated with Playwright CLI session `ir360` and
`scripts/browser_smoke.js` after a fresh boot. See `evidence/browser-validation.json`
and `evidence/waveform-validation.json` for recorded simulator results.
The public project ZIP contains source only. Build locally to create the firmware files
referenced by `wokwi.toml`; compiled third-party firmware is not included.
