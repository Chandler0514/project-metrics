#include <stdint.h>

int g_counter = 0;

static int sanitize(int value) {
    if (value < 0) {
        return 0;
    }
    if (value > 1023) {
        return 1023;
    }
    return value;
}

int calculate_torque(int pedal, int speed) {
    int norm_pedal = sanitize(pedal);
    int base = norm_pedal * 3;
    if (speed > 120) {
        base = base - 50;
    }
    return base;
}
