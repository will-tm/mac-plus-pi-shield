<div align="center">

# Macintosh Plus Pi Shield

**A Raspberry Pi HAT that plugs into the Macintosh Plus analog-board harness in place of the logic board: it drives the built-in CRT and speaker and runs the Pi from the Mac's own power supply.**

<img src="assets/pcb-iso.png" alt="3D render of the shield: the 40-pin Pi socket along the far edge, logic and audio parts in the middle, and the 11-pin harness header along the near edge" width="640">

</div>

> [!CAUTION]
> Untested on hardware. The analog board carries mains and CRT high voltage. Do the [bench checks](#bench-checks-before-the-crt) before connecting the CRT.

Pi 4 preferred (older Pis can't hit the 15.6672 MHz pixel clock). KiCad 10, 2-layer, 65 × 56.5 mm.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/structure-dark.svg">
  <img alt="The Pi's DPI sync pins feed the shield's sync stage, which drives /HSYNC and /VSYNC on J1-3 and J1-5 to the analog board's sweep. DPI blue bits 4 to 7 feed the video stage, 1-bit inverter or grey ladder, to /VIDEO on J1-1. I2S and the GPIO 26 enable feed the PCM5102A and OPA1622 audio stage, which drives the internal speaker on J1-4 and takes ±12 V from J1-8 and J1-10. The Mac's +5 V on J1-6 passes through a polyfuse, TVS and ideal diode to the Pi's 5 V rail." src="assets/structure-light.svg">
</picture>

<p align="center"><img src="assets/pcb-top.png" alt="Top view of the board" width="560"></p>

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
- Fit C13 on every board. This 100 µF, 25 V bipolar capacitor ([Würth 865250453009](https://www.we-online.com/components/products/datasheet/865250453009.pdf)) blocks DC to the speaker. Either orientation works.
- JP1: 1-bit video by default; cut and bridge 2–3 for the experimental grey ladder (likely still B/W on a stock analog board).
- Never power the Pi from USB with the Mac on.

## Bench checks before the CRT

Power from a bench 5 V on J1-6/7, harness unplugged, scope against TP7:

- TP2 (/HSYNC): 16–20 µs low pulse every 44.9 µs.
- TP3 (/VSYNC): ~180 µs low every 16.6 ms; must go and stay low when the Pi halts.
- TP1 (/VIDEO): high in blanking, low on white.
- Audio (±12 V applied, 68 Ω on pin 4): ~0 V DC, clean ~6 Vpp full-scale tone.

First power-up in the Mac: brightness and volume down; switch off if the picture collapses to a line or dot.
