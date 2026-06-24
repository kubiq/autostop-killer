# autostop-killer firmware — ATtiny85
#
#   make            build the .hex
#   make flash      upload via ISP programmer (USBasp/usbtiny/Arduino-as-ISP)
#   make fuses      set fuses (1 MHz internal + BOD @ 2.7 V)
#   make flash-ftdi / fuses-ftdi   program with a SparkFun Beefy 3 (FT231X) bit-bang
#   make clean
#
# Set PROGRAMMER to your ISP: usbasp | usbtiny | stk500v1 (Arduino-as-ISP) | ...
# For Arduino-as-ISP also set PORT and BAUD below.

MCU        = attiny85
F_CPU      = 1000000UL
TARGET     = autostop-killer
PROGRAMMER = usbasp
PORT       = /dev/ttyUSB0
BAUD       = 19200

CC      = avr-gcc
OBJCOPY = avr-objcopy
SIZE    = avr-size

CFLAGS  = -mmcu=$(MCU) -DF_CPU=$(F_CPU) -Os -Wall -Wextra -std=gnu11 \
          -ffunction-sections -fdata-sections
LDFLAGS = -Wl,--gc-sections

# avrdude -P/-b are only needed for serial programmers (Arduino-as-ISP).
AVRDUDE = avrdude -c $(PROGRAMMER) -p t85
ifeq ($(PROGRAMMER),stk500v1)
AVRDUDE += -P $(PORT) -b $(BAUD)
endif

all: $(TARGET).hex

$(TARGET).elf: $(TARGET).c
	$(CC) $(CFLAGS) $(LDFLAGS) -o $@ $<
	$(SIZE) --mcu=$(MCU) -C $@

$(TARGET).hex: $(TARGET).elf
	$(OBJCOPY) -O ihex -R .eeprom $< $@

flash: $(TARGET).hex
	$(AVRDUDE) -U flash:w:$(TARGET).hex:i

# lfuse 0x62 = internal 8 MHz RC with CKDIV8 (=> 1 MHz), factory default
# hfuse 0xDD = SPI prog enabled, RESET enabled, BOD level = 2.7 V (BODLEVEL=101)
# efuse 0xFF = default
# (For BOD @ 4.3 V instead, use hfuse 0xDC. For no BOD, hfuse 0xDF.)
fuses:
	$(AVRDUDE) -U lfuse:w:0x62:m -U hfuse:w:0xDD:m -U efuse:w:0xFF:m

# --- SparkFun Beefy 3 (FT231X) bit-bang ISP — no dedicated programmer needed ---
# First (once per session): sudo modprobe -r ftdi_sio   (frees the FTDI for libftdi)
FTDI = avrdude -C +ftdi.conf -c beefy3 -p t85

flash-ftdi: $(TARGET).hex
	$(FTDI) -U flash:w:$(TARGET).hex:i

fuses-ftdi:
	$(FTDI) -U lfuse:w:0x62:m -U hfuse:w:0xDD:m -U efuse:w:0xFF:m

clean:
	rm -f $(TARGET).elf $(TARGET).hex

.PHONY: all flash fuses flash-ftdi fuses-ftdi clean
