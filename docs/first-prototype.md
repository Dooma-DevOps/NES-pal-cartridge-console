# First prototype · one working PAL cartridge

**The immediate ask is engineering review, a verified upright socket and access to a bench.** A first assembly sponsor would fund a defined experiment once a designer has finished routing and a supplier has quoted it. The main risk is an electrical mistake that could damage a cartridge or require another board.

## What a sponsor can help prove

| Step | Help needed | Evidence to publish |
| --- | --- | --- |
| 1 · Check fit and design | One 72-pin 2.50 mm upright sample, PCB reviewer and a known-good test cartridge | Measured orientation and dimensions, pin continuity table, review of oscillator enable, power rails and translator direction |
| 2 · Build one board | Layout engineer and assembly partner. Initially populate only J101. | Routed review, resolved design checks, supplier quote and inspection results |
| 3 · Demonstrate PAL | Bench supply, scope, logic analyser, scaler and test time | Rail readings, reset and enable traces, M2 near 1.663 MHz and stable 50 Hz output. Record ten cold starts and a 30-minute run with a rights-cleared test cartridge. Report failures too. |

If a compatible upstream Lattice board and verified cartridge adapter are available, test the core first. Keep power off while inserting or removing cartridges. Check rails with current limiting and no cartridge, verify bus isolation, then use an expendable test board. A 50 Hz picture alone does not establish correct PAL CPU timing.

## Planning allowance in Australian dollars

| First single-slot pilot | Estimate |
| --- | ---: |
| Components | A$205 |
| Bare board lot | A$110 |
| Assembly | A$155 |
| Freight | A$77 |
| Tax and contingency allowance | A$83 |
| **Indicative first assembly** | **A$630** |

These are internal planning estimates from December 2026. No manufacturer quote has been received for a routed board. The allowance excludes engineering, debugging, another board revision, enclosure, controller, external power supply, scaler and test equipment. Offer an in-kind contribution or ask for a current quote and agreed scope before committing funds. No retail price, return, delivery date or hardware reward is offered.

## What comes next

Test more cartridge types, battery saves, the second slot and controller timing separately. Leave SD boot, USB storage, integrated video and case tooling for later milestones. Firmware rights, radio qualification, video licensing, product compliance and manufacturing costs require their own review before any sale.

To propose support, open an issue titled **Prototype support** with the step number, equipment or expertise offered and any public conditions. Please keep addresses, private quotes and financial information out of the issue.
