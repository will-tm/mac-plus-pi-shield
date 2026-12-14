# Repository Guidelines

## Project Structure

Open `mac-plus-pi-shield.kicad_pro` in KiCad 10. The matching `.kicad_sch` and `.kicad_pcb` files contain the schematic and two-layer board. Keep component references, quantities, and DNP flags in `mac-plus-pi-shield-bom.csv` aligned with the schematic.

`MacPlusShield.kicad_sym` defines the J1 harness connector. `MacPlusShield.pretty/` holds its keyed footprint and the HAT mounting hole. `MacPlusShield.3dshapes/` holds STEP models missing from KiCad's library (J1, F1, Keystone 5015 test points), built by `generate.py` with CadQuery. `assets/` holds the README renders and diagrams. Keep library paths relative to `${KIPRJMOD}` in `sym-lib-table` and `fp-lib-table`.

## Editing and Layout

- Preserve the 65 × 56.5 mm outline, mounting holes, and bottom-side J2 socket placement. Leave J1 position 2 empty for the harness key.
- Keep traces unlocked. Refill both GND zones before adding ground traces. Only route a ground trace where the pours cannot provide an adequate return path.
- Use 0.25 mm for ordinary signals and follow the project net classes for supply routing.
- Indent `mac-plus-dpi-overlay.dts` with tabs and use lowercase labels such as `macplus_dpi_pins`. Check GPIO changes against the pin table in `README.md` and preserve the I2S pins.

## Build and Verification

Run these commands from the project root with KiCad 10’s `kicad-cli` and the device tree compiler (`dtc`) on your PATH.

```sh
out=$(mktemp -d)
kicad-cli sch erc --exit-code-violations -o "$out/erc.rpt" mac-plus-pi-shield.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations \
  -o "$out/drc.rpt" mac-plus-pi-shield.kicad_pcb
dtc -@ -I dts -O dtb -o "$out/mac-plus-dpi.dtbo" mac-plus-dpi-overlay.dts
```

After placement changes, re-render the README images:

```sh
kicad-cli pcb render -o assets/pcb-iso.png -w 1600 -h 1000 --quality high \
  --perspective --rotate '-50,0,20' --zoom 0.7 mac-plus-pi-shield.kicad_pcb
kicad-cli pcb render -o assets/pcb-top.png -w 1400 -h 1220 --quality high \
  mac-plus-pi-shield.kicad_pcb
```

Crop the renders and drop pixels with alpha below 110 to remove the floor shadow.

Review the electrical and board rule reports for violations, unconnected pads, and schematic mismatches. The last command builds the Raspberry Pi overlay. Follow `README.md` for installation, `config.txt` settings, and bench checks before connecting the CRT. Record which checks you performed on hardware.

## Commits and Pull Requests

This checkout has no project Git history. KiCad stores automatic snapshots in `.history/`. Use short imperative subjects such as `Shorten U4 bypass capacitor connections`. Omit AI attribution.

Describe the affected nets or parts, link relevant issues, and report verification results. Include before-and-after board views for placement or routing changes. Exclude local history, lock files, `.kicad_prl` settings, and generated reports.
