# Software and firmware

This is a development specification. Only bench control, host indexing, mapper simulation and a browser preview are available. Controller pairing, storage handover, the mapper link and updates below are targets.

## Available sources

| Component | What works in this package |
| --- | --- |
| Pico 2 W bench firmware | Power button, reset sequencing, fixed test guards and slot selection while off. The two controller data outputs default to released. |
| Media utility | Prepare folders, parse iNES/NES 2.0 files, index metadata and report rejected images |
| Mapper 0 HDL | Synthesizable PRG/CHR and CIRAM decode module. It exposes enables for the cartridge memory and output buffers. |
| Browser menu | Play, simulated pairing, USB ownership, update guidance and shutdown. It imports a real library index. |
| Game FPGA | External FPGA-DENDY dependency. Check the package, 105 assigned signals, power and PAL straps before programming. No FPGA image is included. |

## Bench firmware

Build with a Pico SDK checkout, Arm Embedded toolchain, CMake and Ninja. Set the SDK path to your checkout. The bench program needs no file system, Bluetooth library or console application.

    cmake -S software/pico -B build/pico -G Ninja -DPICO_BOARD=pico2_w
    cmake --build build/pico

The SDK may download or locate picotool. The UF2 target is pal_nes_bench.uf2. Program the Pico through BOOTSEL before wiring power. The Power button starts and stops the game rail. In this bench build a short press of Pair while off changes the start slot. A periodic front LED blink while off marks internal slot selection. A logic analyser should show reset asserted before the slot net changes or the game rail is removed. The production Pair button opens the Bluetooth pairing window.

The control logic includes an explicit media-sync status and a shutdown timeout. Replace the bench MEDIA_DONE response with a completed save and filesystem sync. In a fault or timeout, the board stays powered and the UI offers retry. GPIO16 controls the power switch, GPIO17 holds the game reset and GPIO13 selects the internal slot. Keep power off by default after a Pico reset and on first connection to a computer.

## Bluetooth and controller timing

Use Bluepad32 on Pico 2 W. Support two bonded HID controllers. Assign players in pairing order and write a cleared state when one disconnects. Implement both internal NES controller ports in PIO or equivalent timing hardware. Snapshot A, B, Select, Start, Up, Down, Left, Right on the console latch. The wire uses active-low button bits and the motherboard inverts them onto CPU D0. Validate the clock polarity and turnaround on Rev A0 before enabling input in games. The operating firmware must refresh button state out of band, with no Bluetooth callbacks in the NES bus timing path.

## Internal cartridge service link

J103 is a 3.3 V point-to-point SPI link between the Pico and the mapper module. Assign GPIO9 MISO, GPIO10 CS_N, GPIO11 SCK and GPIO12 MOSI. Use PIO or software SPI for these pins. Start at 1 MHz, mode 0, 8-bit MSB first. The mapper powers up output-disabled while the console controls reset and slot routing. Memory and FPGA buses in the module remain local to the cartridge.

Proposed protocol version 1 uses one request per asserted CS. Each transaction starts with one opcode, one protocol byte, a four-byte little-endian offset and a two-byte little-endian byte count. Payload and a four-byte CRC32 follow for write commands. The receiver checks opcode, count, bounds and CRC before writing. GET_STATUS is a separate transaction so either side can prepare a response after CS rises. Keep transfers within 1024 bytes per request.

| Opcode | Purpose |
| --- | --- |
| 0x10 IDENTIFY | Return version, board identity, capacities and mapper availability |
| 0x11 BEGIN_IMAGE | Invalidate prior staging. Declare mapper, timing, mirroring, memory sizes and expected identity. |
| 0x12 WRITE_PRG | Write staged PRG bytes and acknowledge the offset |
| 0x13 WRITE_CHR | Write staged CHR ROM bytes or clear CHR RAM during prepare |
| 0x14 COMMIT_IMAGE | Verify lengths and image CRC32, then make the staged image available. Refuse partial or conflicting data. |
| 0x15 GET_STATUS | Return state, error code, acknowledged offset and expected next offset |
| 0x16 READ_SAVE | Return a chunk of a stable PRG/CHR NVRAM snapshot |
| 0x17 WRITE_SAVE | Restore a verified save image before the CPU leaves reset |
| 0x18 ABORT | Keep cartridge outputs inactive, discard partial transfer |
| 0x19 BOOT_TO_MENU | Select the module's own menu image for the next reset |

A retry at a committed offset with the same verified data is idempotent. A conflicting retry causes ABORT. Only a fully verified image moves to READY. On lost SPI, a partially received frame, or a handheld restart, hold the console in reset for the internal slot and allow the physical-slot path. The opcode table is a hardware integration contract. The supplied decoder does not implement the transfer receiver.

## Updates and recovery

Start with Pico BOOTSEL and the J201 external MachXO2 programmer. Integrated updates must validate target ID, version, size and hash before programming. Use a signed manifest for builds another user could install. Keep a working recovery image available and keep J201 disconnected from the external programmer when enabling Pico-driven JTAG with JP201. Exercise failed-image and interrupted-update cases before enabling the menu's Update action as a real command.
