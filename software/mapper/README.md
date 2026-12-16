# Internal cartridge mapper starter

The physical-cartridge boot path uses the published MachXO2 console image. This mapper-0 decoder is for a separate cartridge FPGA on J102. It implements PRG mirroring, CHR read/write select and CIRAM mirroring. The cartridge board provides physical memory, SPI loading, bus drive and electrical translation.

Use separate 32 KiB PRG and 8 KiB CHR memories for the first hardware test. Keep PRG writes disabled from the NES bus. CHR RAM writes use PPU /WR when the image specifies writable CHR. Connect CIRAM, CPU data and PPU data to direction-controlled and translated cartridge I/O. Initialise the active input low and keep it low throughout image loading. Verify data setup and hold times on the bench.

Run the test with Icarus Verilog.

    iverilog -g2012 -o nrom-test nrom_decode.v test_nrom.v
    vvp nrom-test

The test covers inactive drive, both PRG sizes, CHR reads and RAM writes, illegal simultaneous PPU strobes and both nametable mirroring modes. The J103 transfer protocol and ownership rules are in the software and storage documents.
