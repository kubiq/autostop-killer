/*
 * autostop-killer — Hyundai i30N (2023 FL) ISG auto-defeat
 * ----------------------------------------------------------
 * Target : ATtiny85 @ 1 MHz (internal RC, factory CKDIV8 — no clock fuse change)
 * Power  : fed from ignition-switched 12V -> 78L05 -> 5V, so every key-on is a
 *          fresh power-up = exactly one run of main() = one button press.
 *
 * Behaviour each ignition cycle:
 *   1. drive PB0 low (MOSFET Q1 off) immediately
 *   2. wait STARTUP_MS  (engine cranks/starts, BCM wakes)
 *   3. drive PB0 high for PRESS_MS  -> Q1 pulls the ISG signal to GND = one
 *      "press" of the factory ISG OFF button
 *   4. drive PB0 low (release) and sleep (power-down) until power is removed
 *
 * PB0 = physical pin 5 -> R1/Q1 gate (net ISG_DRIVE).
 *
 * Tuning: if a press is ever missed, raise STARTUP_MS (give the car more time)
 * or PRESS_MS. A single press is correct because ISG always boots to ON.
 */

#define F_CPU 1000000UL          /* matches factory lfuse 0x62 (8 MHz / 8) */

#include <avr/io.h>
#include <util/delay.h>
#include <avr/sleep.h>
#include <avr/interrupt.h>

#define ISG_PIN    PB0           /* output to MOSFET gate; HIGH = press */
#define STARTUP_MS 6000U         /* delay after power-on before pressing */
#define PRESS_MS    700U         /* how long to hold the "button" down   */

/* _delay_ms wants a compile-time constant for accuracy, so step in chunks. */
static void hold_ms(uint16_t ms)
{
    while (ms >= 100U) { _delay_ms(100); ms -= 100U; }
    while (ms--)       { _delay_ms(1);             }
}

int main(void)
{
    /* PB0 output + LOW first, so a glitchy/bouncing power-up cannot press. */
    DDRB  |=  (1 << ISG_PIN);
    PORTB &= ~(1 << ISG_PIN);

    ADCSRA &= ~(1 << ADEN);      /* ADC unused — turn it off to save power */

    hold_ms(STARTUP_MS);         /* let the engine start & the BCM come up */

    PORTB |=  (1 << ISG_PIN);    /* press   */
    hold_ms(PRESS_MS);
    PORTB &= ~(1 << ISG_PIN);    /* release */

    /* One press done for this ignition cycle. Sleep until power is cut. */
    set_sleep_mode(SLEEP_MODE_PWR_DOWN);
    cli();                        /* no wake source enabled => sleep till reset */
    sleep_enable();
    sleep_cpu();

    for (;;) { }                 /* never reached */
    return 0;
}
