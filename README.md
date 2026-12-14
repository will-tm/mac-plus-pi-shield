# Macintosh Plus Pi Shield

Raspberry Pi HAT that replaces the Mac Plus logic board on the analog-board harness: DPI → CRT video, I2S DAC + ±12 V amp → internal speaker, Mac +5 V → Pi. Pi 4 preferred (older Pis can't hit the 15.6672 MHz pixel clock). KiCad 10, 2-layer, 65 × 56.5 mm.

## J1 harness (analog board J4, Molex KK 396, pin 2 = key)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | /VIDEO (low = white) | 7 | GND |
| 2 | key | 8 | −12 V |
| 3 | /HSYNC | 9 | GND |
| 4 | speaker | 10 | +12 V |
| 5 | /VSYNC | 11 | BAT (test pad only) |
| 6 | +5 V | | |

Pinout from Apple schematics 050-0159-A and 050-0074-C. **Unverified:** 3.96 mm pitch and speaker impedance (~63 Ω) — measure the harness before soldering J1.

## Pi pins

| GPIO | Function |
|---|---|
| 2, 3 | DPI VSYNC, HSYNC (active high) |
| 11 | DPI B7 → 1-bit video |
| 8, 9, 10 | DPI B4–B6 → grey ladder only |
| 18, 19, 21 | I2S → PCM5102A |
| 26 | AMP_EN (high = on, pulled down) |

All other GPIOs are free.

## Software (untested on hardware)

```sh
dtc -@ -I dts -O dtb -o mac-plus-dpi.dtbo mac-plus-dpi-overlay.dts
sudo cp mac-plus-dpi.dtbo /boot/firmware/overlays/
```

`config.txt` (remove `dtoverlay=vc4-kms-v3d`; KMS ignores `dpi_timings`):

```ini
dtparam=i2c_arm=off
dtparam=spi=off
dtparam=audio=off
dtoverlay=mac-plus-dpi
dtoverlay=hifiberry-dac
gpio=26=op,dh
enable_dpi_lcd=1
display_default_lcd=1
framebuffer_width=512
framebuffer_height=342
framebuffer_depth=32
dpi_group=2
dpi_mode=87
dpi_output_format=0x46017
dpi_timings=512 0 14 178 0 342 0 0 4 24 0 0 0 60 0 15667200 1
```

Pre-Pi 4: use `dpi_timings=1024 0 28 356 0 342 0 0 4 24 0 0 0 60 0 31334400 1`.

## Assembly notes

- J2 (2×20 socket) on the bottom; 11 mm M2.5 standoffs. Pull pin 2 from J1 before soldering; trim J1 leads flush.
- U2 must be TI SN74AHCT123A (R6/R7 assume its timing constant).
- U3 (OPA1622) exposed pad is on −12 V, not GND.
- Speaker output is DC coupled. To block DC, cut JP2 and fit C13 (100 µF bipolar).
- JP1: 1-bit video by default; cut and bridge 2–3 for the experimental grey ladder (likely still B/W on a stock analog board).
- Never power the Pi from USB with the Mac on.

## Bench checks before the CRT

Power from a bench 5 V on J1-6/7, harness unplugged, scope against TP7:

- TP2 (/HSYNC): 16–20 µs low pulse every 44.9 µs.
- TP3 (/VSYNC): ~180 µs low every 16.6 ms; must go and stay low when the Pi halts.
- TP1 (/VIDEO): high in blanking, low on white.
- Audio (±12 V applied, 68 Ω on pin 4): ~0 V DC, clean ~6 Vpp full-scale tone.

First power-up in the Mac: brightness and volume down; switch off if the picture collapses to a line or dot.
