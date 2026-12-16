# Contributing

Start with a small, reproducible issue. Include the board revision, the affected reference or file, expected and actual behaviour and the test method. Useful first tasks include checking XO2 enable, verifying a connector sample and expanding mapper tests.

## Run the checks

Use a C11 compiler, Python 3.9+ and Icarus Verilog. Run from the repository root. No commercial games or hardware are required.

    mkdir -p build
    cc -std=c11 -Wall -Wextra software/pico/console_control.c software/pico/test_console_control.c -o build/controller
    ./build/controller
    python3 -m unittest discover -s software/tools
    iverilog -g2012 -o build/nrom software/mapper/nrom_decode.v software/mapper/test_nrom.v
    vvp build/nrom

The controller test exits silently on success. The Python tests construct synthetic headers and empty data in memory. The Verilog test checks a cartridge decoder. These checks do not validate electrical behaviour or console compatibility.

For the optional firmware build see the [software specification](docs/software-specification.md). The reference build used Pico SDK 2.2.0 with its dependencies, an Arm GNU 14.2.Rel1 toolchain, CMake, Ninja and picotool. Use a verified Pico 2 W pinout. Pair selects the slot while power is off in the bench version. Wireless pairing is a future feature.

## Propose a change

1. Open an issue before large mechanical, interface or licence changes. Separate results from proposed designs.
2. Submit the smallest useful source change. Note which checks you ran and attach only material you have permission to share.
3. Use the [existing licence for the affected file](LICENSE.md). Record upstream names, URLs, licences, dates and modifications in [CREDITS.md](CREDITS.md). Retain notices. Flag uncertain provenance for discussion before submitting.
4. Keep locally generated combined boards, firmware binaries, game files, manuals, proprietary scans, game screenshots, personal data and vendor quotes out of commits. Inspect the changed file list before uploading.

To volunteer as a maintainer, open an issue describing the area you would like to own and a small first milestone.
