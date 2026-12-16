# Sources and changes

**PAL Cartridge Console contributors**, 2026. This independent project used AI assistance for design, code, writing and visual concepts. The illustrated enclosure and fictional Signal Ridge scene are generated concepts. No association with Nintendo or endorsement by the cited authors is implied.

## Material adapted or bundled

| Source | Use and changes | Terms |
| --- | --- | --- |
| [Andrei Korzh · FPGA-DENDY](https://github.com/andkorzh/FPGA-DENDY/tree/c62a46e5c58787799fa9e4fed9e7b5e119e64169) | Derived the KiCad circuit from the [Lattice schematic](https://github.com/andkorzh/FPGA-DENDY/blob/c62a46e5c58787799fa9e4fed9e7b5e119e64169/PCB/Lattice%20PCB/FPGA_DENDY_LAT.sch) and pin assignments from the [Diamond archive](https://github.com/andkorzh/FPGA-DENDY/tree/c62a46e5c58787799fa9e4fed9e7b5e119e64169/LATTICE%20Diamond). This includes game buses, video DAC, audio, controller logic and clocking. On 5 Dec 2026 the project reorganised the circuit into KiCad sheets, changed interfaces, added dual 72-pin switching, Pico supervision, SD, power and USB circuitry and created a new placement. On 16 Dec 2026 it added notices and separated the two sockets for publication. | [GPL v2](hardware/kicad/licenses/FPGA-DENDY-GPL.txt). Editable design sources included. No upstream FPGA archive, bitstream or programming image included. |
| [Daniel Gilbert (loglow) · Tall Dog Electronics · TinyNES Main Board](https://github.com/loglow/TinyNES/tree/main/Main%20Board) | Rev 27, TD-TNES-27-MB, dated 2024-07-04. Source board Git blob `13ce7b72baf00ae263007f5b222c08ad22ed06a1`. On 5 Dec 2026 the project translated the CART-72-2.50-CONN-VERT geometry to KiCad with a new outline, courtyard and pin marker. Updated attribution 16 Dec 2026. | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), [full text](hardware/kicad/licenses/TinyNES-CC-BY-SA-4.0.txt). Applies to the standalone slot library. |
| [KiCad library contributors](https://www.kicad.org/libraries/license/) | Standard footprints used in the board design. Project-specific positions, orientations and field formatting. | CC BY-SA 4.0 with KiCad’s electronic design exception. No standalone standard library collection bundled. |
| [The Barlow Project Authors](https://github.com/jpt/barlow) | Copyright 2017 The Barlow Project Authors. Regular and SemiBold font files used in the menu. | [SIL OFL 1.1](design/menu/fonts/OFL.txt) |

## References and dependencies

- [Redherring32 · OpenTendo](https://github.com/Redherring32/OpenTendo) (TAPR Open Hardware License), [schenkzoola · NES](https://github.com/schenkzoola/NES) (CC BY-SA 4.0) and [Console5 · NES-001](https://wiki.console5.com/wiki/Nintendo_NES-001) informed the study of the original hardware. No copies of their boards, scans or diagrams are bundled.
- [NESdev community](https://www.nesdev.org/wiki/Cartridge_connector) documented connector signals, [cycle timing](https://www.nesdev.org/wiki/Cycle_reference_chart), [controllers](https://www.nesdev.org/wiki/Standard_controller), [iNES](https://www.nesdev.org/wiki/INES) and [NES 2.0](https://www.nesdev.org/wiki/NES_2.0).
- [Raspberry Pi Pico 2 W](https://datasheets.raspberrypi.com/picow/pico-2-w-datasheet.pdf) and [Pico SDK 2.2.0](https://github.com/raspberrypi/pico-sdk/tree/2.2.0) are external dependencies. [Bluepad32 by Ricardo Quesada and contributors](https://github.com/ricardoquesada/bluepad32) and [TinyUSB](https://docs.tinyusb.org/en/latest/reference/class/msc.html) are candidates for future integration. Check all linked components and notices before shipping binaries.
- [OSSC](https://videogameperfection.com/products/open-source-scan-converter/), [Pololu](https://www.pololu.com/product/2858), [Texas Instruments](https://www.ti.com/lit/ds/symlink/sn74cb3q16211.pdf) and [Nexperia](https://assets.nexperia.com/documents/data-sheet/74LVC4245A.pdf) provided component and interface references. [Icarus Verilog](https://github.com/steveicarus/iverilog) was used for simulation.

If a credit, attribution or version is wrong, open an issue with the path, upstream source and proposed correction. Do not attach restricted material.
