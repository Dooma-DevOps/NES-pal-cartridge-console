# Hardware review guide

The schematic has a root sheet plus nine functional sheets. Start at [PAL-Console.kicad_sch](kicad/PAL-Console.kicad_sch). The [placement table](kicad/placement.csv) uses millimetres from the board’s upper-left corner. KiCad’s absolute origin is offset by 20 mm in each axis. The 185 × 140 mm outline is provisional.

| Path | Review question |
| --- | --- |
| J101 / J102 → bus switches → level translators → U1 | Can either 5 V cartridge drive an inactive bus or a 3.3 V pin? Both slots share power. Verify OE and DIR throughout reset and cartridge selection. |
| U1 · LCMXO2-4000HC-4TG144C | Verify all signal assignments against the [pinned FPGA-DENDY sources](../CREDITS.md). J201 is the external programming header. Confirm voltage, package and image before programming. |
| XO2 / JP2 / JP9 | The target is a 17.734475 MHz reference with JP2 closed and JP9 open. XO2 pad 1 is unassigned. For the proposed Epson SG-8018CA, verify the enable function and connect it to GAME_3V3 for continuous operation before layout release. |
| J401 / U401 / U207 | 9 V centre-positive DC input, external Pololu step-down module and Pico 2 W supervisor. Check inrush, polarity, regulator capacity, antenna clearance, USB underside pads and backfeed. USB-C is intended for data and recovery. |
| J502 → external OSSC | Target RGB plus sync and mono audio duplicated to both channels. HDMI output relies on the scaler. No surround implementation. |
| J103 → future cartridge module | The five-wire SPI link still needs cartridge memory, mapper hardware and a loading protocol. Physical game saves normally stay on the cartridge. |

## How the public files fit together

The editable [base board](kicad/PAL-Console.kicad_pcb) has 257 component footprints and four mounting holes. The slot library in [PAL_Console.pretty](kicad/PAL_Console.pretty/) is separate. Run `python3 assemble.py` from the repository root to generate the 259-component placement plus four holes. The script is specific to this revision. It reads the two slots from the footprint, schematic links, pin map and placement table. It does not propagate other design changes or perform routing.

The original A0-P1 placement check reported 499 unrouted connections, two Pico paste keepout findings, five silkscreen overlaps and a USB-C footprint warning. Generic passive symbols limit schematic checks. The publication copy was compared with the original by footprint, pad, net and schematic content. Reopen the generated copy and run fresh schematic and PCB checks in KiCad before relying on it.

## Sharing changes

The design adapts [FPGA-DENDY](../CREDITS.md) under GPL v2. The separate 72-pin footprint adapts TinyNES under CC BY-SA 4.0. Keep them separate when contributing. The [Creative Commons compatibility list](https://creativecommons.org/compatible-licenses/) names GPLv3 in one direction for BY-SA 4.0. It does not list GPLv2. Whether a particular combined PCB is one adaptation requires assessment. Before publishing a combined board, Gerbers or manufacturing bundle, clarify the rights, obtain any additional permissions needed or replace the footprint with an independently designed and verified alternative. This repository makes no claim of commercial product clearance.
