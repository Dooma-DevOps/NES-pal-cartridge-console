#ifndef CONSOLE_CONTROL_H
#define CONSOLE_CONTROL_H

#include <stdbool.h>
#include <stdint.h>

enum console_phase {
    CONSOLE_OFF, CONSOLE_STARTING, CONSOLE_RUNNING, CONSOLE_SYNCING,
    CONSOLE_RESET_GUARD, CONSOLE_LATCHING_SLOT, CONSOLE_FAULT
};

enum media_sync { MEDIA_BUSY, MEDIA_DONE, MEDIA_FAILED };

struct console_control {
    enum console_phase phase;
    uint32_t deadline_ms;
    bool game_enable;
    bool hold_reset;
    bool internal_slot;
    bool requested_slot;
};

void console_init(struct console_control *console);
void console_power(struct console_control *console, uint32_t now_ms);
bool console_select(struct console_control *console, bool internal, uint32_t now_ms);
void console_tick(struct console_control *console, enum media_sync sync, uint32_t now_ms);

#endif
