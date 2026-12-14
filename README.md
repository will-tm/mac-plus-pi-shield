<div align="center">

# Macintosh Plus Pi Shield

**A Raspberry Pi HAT that plugs into the Macintosh Plus analog-board harness in place of the logic board: it drives the built-in CRT and speaker and runs the Pi from the Mac's own power supply.**

<img src="assets/pcb-iso.png" alt="3D render of the shield: the 40-pin Pi socket along the far edge, logic and audio parts in the middle, and the 11-pin harness header along the near edge" width="640">

</div>

> [!CAUTION]
> Untested on hardware. The analog board carries mains and CRT high voltage. Keep the analog board disconnected for the [bench checks](#bench-checks-before-the-crt).

Pi 4 or 3B+. KiCad 10, two layers, 65 × 56.5 mm with a straight left edge. J2 mounts underneath. The shield covers the DSI connector.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/structure-dark.svg">
  <img alt="The Pi's DPI sync pins feed the shield's sync stage, which drives /HSYNC and /VSYNC on J1-3 and J1-5 to the analog board's sweep. DPI blue bits 4 to 7 feed the video stage, 1-bit inverter or grey ladder, through the U8 blanking switch to /VIDEO on J1-1. I2S and the GPIO 26 enable feed the PCM5102A and OPA1622 audio stage, which drives the internal speaker on J1-4 and takes ±12 V from J1-8 and J1-10. The Mac's +5 V on J1-6 passes through a polyfuse, TVS and ideal diode to the Pi's 5 V rail." src="assets/structure-light.svg">
</picture>

<p align="center"><img src="assets/pcb-top.png" alt="Top view of the board" width="560"></p>

U2A keeps closely spaced HSYNC edges from extending the CRT drive pulse. U7A generates the 18 µs drive pulse. U8 switches both JP1 video modes to black during vertical reset or when a watchdog expires. The [timers](https://www.ti.com/lit/ds/symlink/sn74ahct123a.pdf#page=11) detect missing pulses. Check the actual scan rate on the bench.

## J1 harness (analog board J4, Molex KK 396, pin 2 = key)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | /VIDEO (low = white) | 7 | GND |
| 2 | key | 8 | −12 V |
| 3 | /HSYNC | 9 | GND |
| 4 | speaker | 10 | +12 V |
| 5 | /VSYNC | 11 | BAT (test pad only) |
| 6 | +5 V | | |

Pinout from Apple schematics 050-0159-A and 050-0074-C. Check the unplugged harness for 39.6 mm across ten pitches and verify the speaker impedance (nominally ~63 Ω).

## Pi pins

| GPIO | Function |
|---|---|
| 2, 3 | DPI VSYNC, HSYNC (active high) |
| 11 | DPI B7 → 1-bit video |
| 8, 9, 10 | DPI B4–B6 → grey ladder only |
| 18, 19, 21 | I2S → PCM5102A |
| 26 | AMP_EN (high = on, pulled down) |

GPIO20 (J2 pin 38) is unwired but the I²S driver claims it as PCM_DIN. GPIO0 and GPIO1 are reserved for HAT identification.

## Software

### Raspberry Pi OS Bookworm and later

Build both overlays and install them in the firmware overlay directory.

```sh
for name in mac-plus-dpi mac-plus-dpi-kms; do
    dtc -@ -I dts -O dtb -o "$name.dtbo" "$name-overlay.dts"
    sudo cp "$name.dtbo" /boot/firmware/overlays/
done
```

Use this block once in `/boot/firmware/config.txt`. On a Pi 3B+, use `dtoverlay=mac-plus-dpi-kms,pi3` to double the horizontal pixel counts and clock. The custom [KMS](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#display-parallel-interface-dpi) overlay selects only six DPI pins. Omit the generic DPI overlay because its RGB888 setting also takes the I²S and amplifier pins.

```ini
dtparam=i2c_arm=off
dtparam=spi=off
dtparam=audio=off
gpio=26=op,dl
dtoverlay=vc4-kms-v3d
dtoverlay=mac-plus-dpi-kms
dtoverlay=hifiberry-dac
```

### Legacy firmware display stack

Install `mac-plus-dpi.dtbo` in the boot overlay directory (`/boot/overlays/` on older images). Keep the three `dtparam` lines, GPIO26 low and `hifiberry-dac`. Replace both display overlays above with this block. [Bit 13](https://pip.raspberrypi.com/documents/RP-003471-WP#page=6) must stay clear for VSYNC.

```ini
dtoverlay=mac-plus-dpi
enable_dpi_lcd=1
display_default_lcd=1
framebuffer_width=512
framebuffer_height=342
framebuffer_depth=32
dpi_group=2
dpi_mode=87
dpi_output_format=0x44017
dpi_timings=512 0 14 64 114 342 0 0 4 24 0 0 0 60 0 15667200 1
```

For a Pi 3B+, set `framebuffer_width=1024` and `dpi_timings=1024 0 28 128 228 342 0 0 4 24 0 0 0 60 0 31334400 1`.

### Audio enable

Keep GPIO26 low and audio playback stopped whenever either amplifier rail is absent. The [OPA1622 enable input](https://www.ti.com/lit/ds/symlink/opa1622.pdf#page=16) can backfeed an unpowered supply. With both ±12 V rails stable, run `pinctrl set 26 op dh` to enable sound. Stop playback and run `pinctrl set 26 op dl` before removing either rail. On legacy images use `raspi-gpio` in place of `pinctrl`.

## Assembly notes

- J2 (2×20 socket) on the bottom; 11 mm M2.5 standoffs. Pull pin 2 from J1 before soldering; trim J1 leads flush.
- Fit TI SN74AHCT123ADR (SOIC-16) at both U2 and U7. The RC values depend on its timing constant.
- U3 (OPA1622) exposed pad is on −12 V, not GND.
- Fit C13 on every board. This 100 µF, 25 V bipolar capacitor ([Würth 865250453009](https://www.we-online.com/components/products/datasheet/865250453009.pdf)) blocks DC to the speaker. Either orientation works.
- JP1: 1-bit video by default; cut and bridge 2–3 for the experimental grey ladder (likely still B/W on a stock analog board).
- Use one 5 V source at a time. Disconnect the harness before powering the Pi from USB.
- Budget **2 A total on J1 pin 6 at up to 50 °C** for the shield, Pi and USB loads. [F1](https://www.bourns.com/docs/product-datasheets/mf-msmf.pdf#page=10) holds 3 A at 23 °C and 2.43 A at 50 °C. Its 5 A trip rating is separate. Use a powered USB hub for higher peripheral loads.
- [Apple’s supply limits](https://vintageapple.org/inside_o/pdf/Guide_to_Macintosh_Family_Hardware_2nd_Edition_1990.pdf#page=297) assume 3–4.5 A **total** on the Mac’s 5 V rail. Have a qualified technician verify regulation with the replacement load, including idle and startup. The shield cannot guarantee regulation of the original supply.

## Bench checks before the CRT

Leave the Mac disconnected. Feed 5 V to J1 pin 6 with return on pin 7. Reference measurements to TP7. Leave GPIO26 low.

- Check voltage at J1 pin 6 and TP8 during idle, boot and peak intended load. Require 4.75–5.25 V at TP8 and no undervoltage events. Check fuse temperature and current.
- Scope active-high GPIO2 and GPIO3. TP2 should be low for 16–20 µs every 44.93 µs. TP3 should be low for about 180 µs every 16.63 ms. The TP2 falling edge precedes visible data by about 11.36 µs.
- TP1 must be high in blanking and low on white. With a test pattern or signal source, stop each sync separately while requesting white. Expect TP1 high after the corresponding nominal timeout (68 µs after the last horizontal drive starts, 27 ms after the last VSYNC rising edge). TP3 must stay low after vertical timeout. Check for extended TP2 pulses with closely spaced edges. Never drive a pin against a connected Pi output.
- For audio, connect a 68 Ω dummy load from J1 pin 4 to ground. Apply −12 V at pin 8 and +12 V at pin 10 before enabling U3. Expect near-zero steady DC and about 5.8 Vpp for equal, in-phase full-scale 1 kHz sine waves on both channels.

Keep the CRT disconnected if any check fails. Switch off immediately if the image collapses to a line or dot.
