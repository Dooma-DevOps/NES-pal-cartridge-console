#include <assert.h>
#include "console_control.h"

int main(void) {
    struct console_control control;
    console_init(&control);
    assert(!control.game_enable && control.hold_reset);
    console_power(&control, UINT32_MAX - 15);
    console_tick(&control, MEDIA_DONE, 233);
    assert(control.phase == CONSOLE_STARTING && control.hold_reset);
    console_tick(&control, MEDIA_DONE, 234);
    assert(control.phase == CONSOLE_RUNNING && !control.hold_reset);

    assert(console_select(&control, true, 300));
    assert(!control.internal_slot && control.hold_reset);
    console_tick(&control, MEDIA_DONE, 303);
    assert(!control.internal_slot);
    console_tick(&control, MEDIA_DONE, 304);
    assert(control.internal_slot && control.hold_reset);
    console_tick(&control, MEDIA_DONE, 354);
    assert(control.phase == CONSOLE_RUNNING && !control.hold_reset);

    console_power(&control, 400);
    assert(!console_select(&control, false, 401));
    console_tick(&control, MEDIA_BUSY, 410);
    assert(control.game_enable && !control.hold_reset);
    console_tick(&control, MEDIA_FAILED, 420);
    assert(control.phase == CONSOLE_FAULT && control.game_enable);
    console_power(&control, 430);
    console_tick(&control, MEDIA_BUSY, 5430);
    assert(control.phase == CONSOLE_FAULT && control.game_enable);
    console_power(&control, 5440);
    console_tick(&control, MEDIA_DONE, 5450);
    assert(control.hold_reset && control.game_enable);
    console_tick(&control, MEDIA_DONE, 5454);
    assert(control.phase == CONSOLE_OFF && !control.game_enable && control.hold_reset);
    return 0;
}
