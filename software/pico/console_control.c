#include "console_control.h"

enum {
    STARTUP_GUARD_MS = 250,
    MEDIA_TIMEOUT_MS = 5000,
    RESET_GUARD_MS = 4,
    SLOT_GUARD_MS = 50
};

static bool expired(uint32_t now, uint32_t deadline) {
    return (uint32_t)(now - deadline) < UINT32_C(0x80000000);
}

void console_init(struct console_control *c) {
    *c = (struct console_control){.phase = CONSOLE_OFF, .hold_reset = true};
}

void console_power(struct console_control *c, uint32_t now) {
    switch (c->phase) {
    case CONSOLE_OFF:
        c->hold_reset = true;
        c->game_enable = true;
        c->deadline_ms = now + STARTUP_GUARD_MS;
        c->phase = CONSOLE_STARTING;
        break;
    case CONSOLE_RUNNING:
    case CONSOLE_FAULT:
        c->deadline_ms = now + MEDIA_TIMEOUT_MS;
        c->phase = CONSOLE_SYNCING;
        break;
    default:
        break;
    }
}

bool console_select(struct console_control *c, bool internal, uint32_t now) {
    if (c->phase == CONSOLE_OFF) {
        c->internal_slot = internal;
        return true;
    }
    if (c->phase != CONSOLE_RUNNING || c->internal_slot == internal) {
        return false;
    }
    c->requested_slot = internal;
    c->hold_reset = true;
    c->deadline_ms = now + RESET_GUARD_MS;
    c->phase = CONSOLE_LATCHING_SLOT;
    return true;
}

void console_tick(struct console_control *c, enum media_sync sync, uint32_t now) {
    switch (c->phase) {
    case CONSOLE_STARTING:
        if (expired(now, c->deadline_ms)) {
            c->hold_reset = false;
            c->phase = CONSOLE_RUNNING;
        }
        break;
    case CONSOLE_LATCHING_SLOT:
        if (expired(now, c->deadline_ms)) {
            c->internal_slot = c->requested_slot;
            c->deadline_ms = now + SLOT_GUARD_MS;
            c->phase = CONSOLE_STARTING;
        }
        break;
    case CONSOLE_SYNCING:
        if (sync == MEDIA_DONE) {
            c->hold_reset = true;
            c->deadline_ms = now + RESET_GUARD_MS;
            c->phase = CONSOLE_RESET_GUARD;
        } else if (sync == MEDIA_FAILED || expired(now, c->deadline_ms)) {
            c->phase = CONSOLE_FAULT;
        }
        break;
    case CONSOLE_RESET_GUARD:
        if (expired(now, c->deadline_ms)) {
            c->game_enable = false;
            c->phase = CONSOLE_OFF;
        }
        break;
    default:
        break;
    }
}
