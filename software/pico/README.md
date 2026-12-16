# Pico 2 W bench controller

See the [build instructions](../../docs/software-specification.md) and [host tests](../../CONTRIBUTING.md). Source only. This firmware controls reset, power and slot selection. The controller data outputs remain released. No radio pairing or SD writes are implemented.

| GPIO | Intended use |
| --- | --- |
| 3, 4 | Controller data lines |
| 13 | Select slot |
| 14, 15 | Pair and Power buttons |
| 16, 17 | Enable game power and hold reset |
| 22 | External status indicator |

With the game rail off, Pair toggles slot selection. A periodic blink indicates internal slot selection. Verify actual wiring and voltage levels before connecting hardware.
