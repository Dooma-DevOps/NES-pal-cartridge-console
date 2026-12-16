#include "console_control.h"
#include "pico/stdlib.h"

enum {
    SLOT_PIN = 13,
    PAIR_PIN = 14,
    POWER_PIN = 15,
    GAME_ENABLE_PIN = 16,
    HOLD_RESET_PIN = 17,
    STATUS_PIN = 22,
    PAD_ONE_PIN = 3,
    PAD_TWO_PIN = 4
};

struct button {
    bool sample;
    bool was_pressed;
    uint32_t since_ms;
};

static bool pressed(struct button *button, uint pin, uint32_t now) {
    bool sample = !gpio_get(pin);
    if (button->sample != sample) {
        button->sample = sample;
        button->since_ms = now;
    }
    if ((uint32_t)(now - button->since_ms) < 24 || sample == button->was_pressed) {
        return false;
    }
    button->was_pressed = sample;
    return sample;
}

static void output(uint pin, bool high) {
    gpio_init(pin);
    gpio_put(pin, high);
    gpio_set_dir(pin, GPIO_OUT);
}

int main(void) {
    struct console_control console;
    struct button power = {0};
    struct button pair = {0};

    console_init(&console);
    output(HOLD_RESET_PIN, true);
    output(GAME_ENABLE_PIN, false);
    output(SLOT_PIN, false);
    output(STATUS_PIN, false);
    output(PAD_ONE_PIN, true);
    output(PAD_TWO_PIN, true);
    gpio_init(POWER_PIN);
    gpio_pull_up(POWER_PIN);
    gpio_init(PAIR_PIN);
    gpio_pull_up(PAIR_PIN);

    for (;;) {
        uint32_t now = to_ms_since_boot(get_absolute_time());
        if (pressed(&power, POWER_PIN, now)) {
            console_power(&console, now);
        }
        // In bench firmware Pair toggles the slot only while the game rail is off.
        if (pressed(&pair, PAIR_PIN, now) && console.phase == CONSOLE_OFF) {
            console_select(&console, !console.internal_slot, now);
        }

        // No filesystem is mounted by this bench build.
        console_tick(&console, MEDIA_DONE, now);
        gpio_put(HOLD_RESET_PIN, console.hold_reset);
        gpio_put(SLOT_PIN, console.internal_slot);
        gpio_put(GAME_ENABLE_PIN, console.game_enable);
        bool on = console.game_enable || (console.internal_slot && (now % 800u < 90u));
        gpio_put(STATUS_PIN, on);
        sleep_ms(1);
    }
}
