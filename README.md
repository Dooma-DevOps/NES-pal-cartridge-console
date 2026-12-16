# PAL Cartridge Console

**Can a new board run original PAL NES cartridges without salvaging rare chips?** This project pairs a Lattice MachXO2 FPGA with a Raspberry Pi Pico 2 W. The FPGA handles processor, graphics and audio logic. The Pico supervises power and slot selection, with wireless input and storage planned.

**Suitable for a PCB designer and a prototype sponsor.** The first goal is one physical cartridge, stable PAL timing and a repeatable boot. [See the test plan and budget](docs/first-prototype.md) or open a GitHub issue describing the part you can help with.

![Graphite enclosure concept with an upright cartridge and a blue illuminated base](design/enclosure/Graphite-top-loader.png)

*AI-generated industrial design concept. No working console or manufactured case has been demonstrated.*

## What you can try today

| Area | Available now | Still to prove |
| --- | --- | --- |
| [Electronics](hardware/kicad/) | Ten editable KiCad sheets, [parts](hardware/kicad/bill-of-materials.csv), [pin map](hardware/kicad/pin-map.csv), four-layer placement | Route the board, verify power, voltage translation and cartridge timing |
| [Controller firmware](software/pico/) | Bench code for reset, power and slot selection | Pair two wireless controllers, recover from disconnects and protect saves during shutdown |
| [Game loading](docs/storage-specification.md) | Host indexing utility and [mapper 0 simulation](software/mapper/) | Cartridge-side memory board, SD loading, USB file transfer and reliable saves |
| [Menu](design/menu/index.html) | Interactive desktop simulation | On-console menu, video and audio tests with an external scaler |

> **Do not order boards from this snapshot.** The original A0-P1 placement had zero routed tracks and 499 missing connections. The public base board also omits the two sockets until you assemble the local copy below.

### Try the menu

Download the repository, extract it and open `design/menu/index.html` in a browser. Use the arrow keys, Enter and Escape. The menu simulates hardware events and works with fictional sample titles. No games are included.

![Simulated system menu showing the proposed 50 Hz output](design/menu/System-preview.png)

### Inspect the hardware

Run the following from the repository root with Python 3.9 or newer. It needs no downloads or additional Python packages.

    python3 assemble.py

Open `build/kicad/PAL-Console.kicad_pro` in KiCad 9. The script places J101 and J102 from a separately licensed library, using the published coordinates and pin assignments. It refuses to overwrite an existing build. Keep edits backed up outside the generated folder. See [hardware notes](hardware/README.md) before modifying or redistributing it.

### Contribute or sponsor

- **Board designers** can review the clock enable, cartridge connector, power sequencing and bus direction. Start with [the first test](docs/first-prototype.md).
- **Developers** can [run the tests](CONTRIBUTING.md) and review the [firmware design](docs/software-specification.md).
- **Sponsors** can offer socket samples, assembly time, lab access or help with a quoted pilot board. Open an issue titled **Prototype support** with the milestone and type of help. Keep personal and payment details private. No preorders or investments are being accepted here.

## Credits and reuse

This work builds on [Andrei Korzh’s FPGA-DENDY](https://github.com/andkorzh/FPGA-DENDY) and [Daniel Gilbert’s TinyNES](https://github.com/loglow/TinyNES). [OpenTendo](https://github.com/Redherring32/OpenTendo), [schenkzoola’s NES documentation](https://github.com/schenkzoola/NES), Console5 and the NESdev community helped establish the hardware references.

See [source credits and changes](CREDITS.md) and [licences by file](LICENSE.md). Commercial reuse of the original software and documentation is welcome under the stated terms. This independent compatibility project has no affiliation with Nintendo. Names identify the intended cartridge format and technical dependencies.
