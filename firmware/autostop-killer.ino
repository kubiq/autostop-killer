/*
 * autostop-killer — Arduino sketch alternative (ATtiny85)
 *
 * Use with ATTinyCore (https://github.com/SpenceKonde/ATTinyCore):
 *   Board       : ATtiny25/45/85
 *   Chip        : ATtiny85
 *   Clock       : 1 MHz (internal)
 *   B.O.D.      : 2.7 V
 * then "Burn Bootloader" once (sets the fuses), and upload with an ISP programmer.
 *
 * Simpler than the bare-metal C but does not sleep — it spins in loop() drawing
 * ~1 mA. That's fine on ignition-switched power. For low-power sleep, use the .c.
 *
 * PB0 = Arduino pin 0 = physical pin 5 -> MOSFET gate (net ISG_DRIVE).
 */

const uint8_t ISG_PIN    = 0;      // PB0
const uint16_t STARTUP_MS = 6000;  // wait after power-on before pressing
const uint16_t PRESS_MS   = 700;   // how long to hold the "button"

void setup() {
  pinMode(ISG_PIN, OUTPUT);
  digitalWrite(ISG_PIN, LOW);      // MOSFET off

  delay(STARTUP_MS);               // let the engine start & BCM wake
  digitalWrite(ISG_PIN, HIGH);     // press
  delay(PRESS_MS);
  digitalWrite(ISG_PIN, LOW);      // release
}

void loop() {
  // nothing — exactly one press per power-up (ISG always boots to ON)
}
