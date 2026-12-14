# Macintosh Plus Pi Shield

Raspberry Pi shield (HAT outline, no ID EEPROM) that takes the place of the Macintosh Plus logic board on the analog-board harness. It drives the internal CRT from the Pi's DPI output, the internal speaker through the harness from an I2S DAC and a +/-12 V output amplifier, and powers the Pi from the Mac's +5 V.

Fits the Pi 4 and the Pi 3B+ (same 40-pin header and HAT mounting). The Pi 4 is preferred: nerdhut.de reports that boards before the Pi 4 cannot generate the 15.6672 MHz DPI pixel clock.

KiCad 10.0 project. 2-layer, 65 x 56.5 mm.

| File | Content |
|---|---|
| `mac-plus-pi-shield.kicad_pro/.kicad_sch/.kicad_pcb` | project, schematic, routed board |
| `MacPlusShield.kicad_sym`, `MacPlusShield.pretty/` | J1 symbol; keyed KK 396 header and HAT mounting-hole footprints |
| `mac-plus-dpi-overlay.dts` | device-tree overlay that muxes only the DPI pins the shield uses |
| `mac-plus-pi-shield-bom.csv` | BOM with manufacturer, MPN and LCSC numbers |

## J1: Mac Plus analog-board harness

Logic board connector J8 "POWER" = analog board J4. 11 positions, position 2 is the key (no pin on the board, plugged hole in the cable housing). Video and sync are 5 V TTL, active low.

| Pin | Signal | Direction | Use on the shield | Status | Source |
|---|---|---|---|---|---|
| 1 | /VIDEO (low = white) | shield -> Mac | JP1: 1-bit inverter (default) or grey ladder, 47 R | verified | [1] [3] [4] |
| 2 | key, no pin | - | no pad | verified | [1] [3] [4] |
| 3 | /HSYNC | shield -> Mac | U2 one-shot, 18 us low, 47 R | verified | [1] [3] [4] |
| 4 | SPKR (speaker, returns to GND on the analog board) | shield -> Mac | OPA1622 output through 10 R | verified | [1] [2] [3] [4] |
| 5 | /VSYNC (low = retrace) | shield -> Mac | U1 NOR, 47 R | verified | [1] [3] [4] |
| 6 | +5 V | Mac -> shield | polyfuse, TVS, ideal diode -> Pi 5 V | verified | [1] [2] [3] [4] |
| 7 | GND | - | GND | verified | [1] [3] [4] |
| 8 | -12 V | Mac -> shield | amplifier V-, test pad | verified | [1] [2] [3] [4] |
| 9 | GND | - | GND | verified | [1] [2] [3] [4] |
| 10 | +12 V | Mac -> shield | amplifier V+, test pad | verified | [1] [2] [3] [4] |
| 11 | BAT (4.5 V clock battery, diode-ORed with +5 V) | Mac -> shield | test pad only | verified | [1] [2] [3] [4] |

"Verified" means the pin function is read from Apple's schematics [1] and [2] and agrees with [3] and [4]. Nothing was measured on hardware.

UNVERIFIED:

- Connector family and pitch. Molex KK 396 (3.96 mm), board header 26-60-4110, cable housing 09-50-3111: forum identifications only [5]. Measure the harness (10 pitches = 39.6 mm) before buying or soldering J1.
- Speaker impedance (reported as 63 ohm, 0.25 W [6]). Measure pin 4 to GND on the harness.

Sources:

1. Apple schematic 050-0159-A, "Mac+ main logic PCB", connector J8 (bitsavers.org/pdf/apple/mac/schematic/050-0159-A_MacPlus.tif)
2. Apple schematic 050-0074-C, "Sweep/power supply", sheet 1 of 3: J4 and J3 (bitsavers.org/pdf/apple/mac/schematic/Plus_Power_Supply.tif)
3. T. H. Lee, "Classic Mac Tech Info" v1.1, sections 2-4 and figure 8 (vintageapple.org/gamba2/images/plus_analog.PDF)
4. applefritter.com/node/7656
5. tinkerdifferent.com threads 2980 and 3426
6. 68kmla.org forum post, read as a search-result excerpt only (the site blocks automated access, including thread 5548)

## Pi pins

| GPIO (pin) | Function | Goes to |
|---|---|---|
| 2 (3) | DPI VSYNC, active high | U1 NOR, U2 watchdog |
| 3 (5) | DPI HSYNC, active high | U2 one-shot |
| 11 (23) | DPI blue bit 7 | U1 inverter (1-bit video) and ladder MSB |
| 8, 9, 10 (24, 21, 19) | DPI blue bits 4, 5, 6 | grey ladder only |
| 18, 19, 21 (12, 35, 40) | I2S BCLK, LRCLK, DOUT | PCM5102A |
| 26 (37) | AMP_EN, high = speaker amplifier on | OPA1622 EN through 1 k, 10 k pull-down |
| pins 2, 4 | 5 V | from the Mac through F1, D1, Q1 |

GPIO 0/1 (PCLK, DE) are not connected. All other GPIOs are free.

## Signals produced

| Signal | Timing | When the Pi sends no sync |
|---|---|---|
| /HSYNC | 18 us low pulse (R6 x C5; Mac Plus: 18.45 us) starting at the rising edge of DPI HSYNC, 22.25 kHz | stays high (horizontal driver off, no high voltage) |
| /VSYNC | low while DPI VSYNC is high (4 lines), 60.15 Hz | held low after 27 ms (R7 x C6): vertical integrator in reset |
| /VIDEO, 1 bit | low when B7 is high | high (black) |

## Audio

PCM5102A (I2S, 3-wire, SCK low) -> OPA1622 inverting summer on the Mac's +12 V / -12 V -> 10 ohm -> J1 pin 4. The speaker stays connected through the harness; it returns to GND on the analog board.

- DAC straps: FMT low (I2S), FLT low (normal filter), DEMP low, XSMT high. It has its own 3.3 V regulator (U5) so the charge pump and DAC reference stay off the Pi's 3V3 rail.
- Level: Vout = (R10 / R8) x (L + R), inverted. With R8 = R9 = 10 k and R10 = 5.6 k, digital full scale gives 2.35 Vrms (6.6 Vpp). R10 is to be set after the speaker has been measured: 5.6 k to 6.8 k gives 2.35 to 2.86 Vrms (8 Vpp). C8 across R10 is the 28 kHz low-pass.
- Only channel A of the OPA1622 is used, as a summer: one stage gives mono sum, gain and filter, and the DAC outputs see a virtual ground. Channel B is a follower with a grounded input, the usual termination for an unused op amp.
- Output: R11 (10 ohm) in series isolates the cable capacitance; the OPA1622 is specified for more than 600 pF directly, so no further network is fitted. JP2 bridges the footprint of C13. As delivered the output is DC coupled. To block DC, cut JP2 and fit C13: 100 uF, 16 V or more, bipolar (non-polarised) type, since the signal swings both ways around 0 V. UNVERIFIED: that a bipolar part exists in the 6.3 x 7.7 mm footprint.
- DC coupling means a fault that pins the amplifier output at a rail puts up to 12 V on the speaker. Fit C13 if that risk is not acceptable.
- Supplies: each rail has 10 ohm in series (R25, R26), 10 uF and 100 nF at the amplifier. The thermal pad is on V- as the datasheet requires.
- Enable: GPIO 26 drives EN through R12; R13 pulls it low, so the amplifier is off until the Pi turns it on. Either add `gpio=26=op,dh` to config.txt (on from the firmware stage) or set the pin high from a script after the sound card is up (`pinctrl set 26 op dh`), and low again before shutdown.
- No hardware volume: use a software volume control.

## Device-tree overlay and config.txt

UNTESTED: nothing below has run on hardware, including DPI and I2S working at the same time.

Build and install the overlay on the Pi:

```sh
dtc -@ -I dts -O dtb -o mac-plus-dpi.dtbo mac-plus-dpi-overlay.dts
sudo cp mac-plus-dpi.dtbo /boot/firmware/overlays/    # /boot/overlays/ on older systems
```

It switches GPIO 2, 3 and 8-11 to ALT2 (DPI). For 1-bit video only, change `brcm,pins` to `<2 3 11>`.

`config.txt` (firmware display stack: remove or comment out `dtoverlay=vc4-kms-v3d`; `dpi_timings` is ignored under KMS, and the stock KMS DPI overlay claims at least GPIO 0-21):

```ini
dtparam=i2c_arm=off
dtparam=spi=off
dtparam=audio=off
dtoverlay=mac-plus-dpi
dtoverlay=hifiberry-dac
gpio=26=op,dh
enable_dpi_lcd=1
display_default_lcd=1
overscan_left=0
overscan_right=0
overscan_top=0
overscan_bottom=0
framebuffer_width=512
framebuffer_height=342
framebuffer_depth=32
dpi_group=2
dpi_mode=87
dpi_output_format=0x46017
dpi_timings=512 0 14 178 0 342 0 0 4 24 0 0 0 60 0 15667200 1
```

- `hifiberry-dac`: the stock overlay for a PCM5102A without control interface; the ALSA card is `sndrpihifiberry`.
- `gpio=26=op,dh` enables the speaker amplifier at boot; leave it out if a script controls GPIO 26.
- `dpi_output_format=0x46017`: format 7 (24-bit, blue on GPIO 4-11) as in nilseuropa/mac_classic_crt_pi_hat (`0x76017`), with the HSYNC and VSYNC invert bits (16, 17) cleared so both syncs are active high. Timing values are that project's (704 x 370 total, 15.6672 MHz).
- Pixel clock on boards before the Pi 4: if the line rate at TP2 is not 22.25 kHz, double the horizontal timing so one Mac pixel is two DPI pixels: `dpi_timings=1024 0 28 356 0 342 0 0 4 24 0 0 0 60 0 31334400 1`. The shield needs no change.

## Greyscale path (optional, experimental, untested)

JP1 selects what drives J1 pin 1. As delivered, pads 1-2 are joined by a track: 1-bit video (silkscreen "1B"). For the ladder, cut that track and bridge pads 2-3 ("4B").

- Blue bits 4-7 (GPIO 8-11) are inverted by U6 (74AHCT04) and feed an R-2R ladder (R14-R21, 1 %). Inversion is in hardware, so blanking (data 0) is black. Q3 buffers the ladder; TP9 is its output: about 4 V for level 0 (black) down to near 0 V for level 15 (white), 0.3 V per step, with levels 13-15 clipped near 0 V.
- 3-bit operation: leave R23 unpopulated. R24 then holds the LSB leg at a fixed level and GPIO 8 is free.
- Framebuffer: 32-bit (or 24-bit) with R = G = B, so blue bits 4-7 carry the grey level. An 8-bit framebuffer needs a grey-ramp palette loaded by the application.
- Expected result on an unmodified analog board: not greyscale. Per T. Lee's redraw of the video stage [3] (the matching sheet of 050-0074-C is not on bitsavers), J4-1 feeds a 74LS38 TTL gate whose open-collector output switches Q7 (2N3904 with Baker clamp, 1 k collector load from +30 V). That is a saturating switch with a threshold near 1.3 V, so the 16 levels should collapse to black and white with the split around level 9. For that reason the output is a plain TTL-range swing with no gain or offset trimming. A linear response would need the ladder signal injected after U2 on the analog board.
- To measure: show 16 vertical bars with grey levels 0x00, 0x11 ... 0xFF. Scope TP9 for the 16-step staircase. Then compare with the CRT cathode drive (analog board J2-9, 0 to about 30 V; neighbouring CRT pins carry several hundred volts) or simply look at the picture: graded bars mean a linear stage, two tones mean a switching stage.

## Test points and unlabelled parts

| Silkscreen | Ref | Net |
|---|---|---|
| TP1 VID | TP1 | /VIDEO at J1-1 |
| TP2 HS | TP2 | /HSYNC at J1-3 |
| TP3 VS | TP3 | /VSYNC at J1-5 |
| TP9 GREY | TP9 | grey ladder output (Q3 emitter) |
| GND | TP7 | GND (scope ground) |
| +12, -12, BAT | TP4, TP5, TP6 | J1-10, J1-8, J1-11 |
| +5 | TP8 | Pi 5 V rail (after the ideal diode) |

The DAC and amplifier area (right of U6) is too dense for unambiguous silkscreen references; most passives there, the ladder resistors, U5 and Q3 are unlabelled. Use the F.Fab layer or the board file to locate them.

## Assembly

- All SMT parts are on the top side, grouped below the GPIO header. J2 (2x20 socket, 8.5 mm) goes on the bottom side and is soldered from the top. Use 11 mm M2.5 standoffs.
- J1 is at the edge opposite the GPIO header. Pull pin 2 out of the header before soldering; the board has no hole at that position. Pin 1 is the square pad next to the "1" on the silkscreen. Trim the J1 leads flush on the bottom: they sit above the Pi's own connectors.
- U3 (OPA1622) is a 3 x 3 mm VSON with an exposed pad: reflow or hot air. The pad is on -12 V, not GND. U4 is a 0.65 mm TSSOP.
- C13 is not fitted (see Audio).
- U2 must be a TI SN74AHCT123A (pulse width = 1.0 x R x C). Other '123 families use a different constant and need other values for R6 and R7.
- The grey path (U6, C23, R14-R24, Q3, TP9) can be left unpopulated if only 1-bit video is wanted.
- Do not power the Pi from USB while the Mac is on. Neither the Pi 4 nor the 3B+ has reverse-current protection on its USB input; the shield only blocks current from the Pi into the Mac. F1 holds 2.5 A; whether the Plus supply can deliver what a Pi 4 draws is not verified.
- Board data: 2 layers, 1.6 mm, signal tracks 0.25 mm, supply tracks 0.5 to 1.0 mm, GND and DAC 3.3 V tracks 0.4 mm (GND is also poured on both layers), clearance 0.2 mm, vias 0.7/0.3 mm. The filtered amplifier rails and the fan-out at U3 are 0.25 mm. The +5 V feed has two 0.4 mm necks between GPIO pads 1 and 3, in parallel with a 0.5 mm track around the header. Mounting holes are 2.75 mm non-plated with a 6.2 mm copper-free land, 3.5 mm from the left, right and bottom edges and 4.0 mm from the header edge (56.5 mm variant of the HAT drawing). Display flex cutout only; no camera slot.

## Checks before the CRT is connected

1. Harness: confirm 3.96 mm pitch and the plugged position 2. Measure the speaker: pin 4 to pin 7, expect about 50 to 65 ohm.
2. Mac +5 V: with a load of about 1 A on pin 6, the voltage must be 4.85 to 5.25 V (adjust with the voltage trimmer on the analog board).
3. Power shield and Pi from a bench supply at J1 pin 6 (+5 V) and pin 7 (GND), harness unplugged, and check with a scope against TP7:
   - TP2: high with one low pulse of 16 to 20 us every 44.9 us. The pulse must begin about 0.9 us after the end of the visible line; if it begins at the start of the visible line, the HSYNC polarity is wrong. Change R6 if the width is outside the range.
   - TP3: high with one low pulse of about 180 us every 16.6 ms. Halt the Pi: TP3 must go low and stay low, TP2 must stay high.
   - TP1: high during blanking, low for white pixels.
   - Audio: with +12 V and -12 V on pins 10 and 8 and a 68 ohm resistor from pin 4 to GND, GPIO 26 low: pin 4 must sit at 0 V. GPIO 26 high, no sound playing: DC at pin 4 within about +/-20 mV. Then play a full-scale tone: clean sine of about 6 Vpp at pin 4 while video is running.
4. First power-up in the Mac: brightness turned down, software volume low. Switch off immediately if the picture collapses to a line or a dot.
