/* Enforce the organizer's map and tick limit independently of team code. */
#include "../simula.h"
#include <stdio.h>
#include <stdlib.h>

#ifndef COMPETITION_EXEC_TIME
#define COMPETITION_EXEC_TIME 2000
#endif

void __real_configure(void (*start)(), void (*beh)(), void (*stop)(),
                      int exec_time);

void __wrap_configure(void (*start)(), void (*beh)(), void (*stop)(),
                      int exec_time) {
  (void)stop;
  (void)exec_time;
  if (load_map("map.pgm") != 0) {
    fprintf(stderr, "Error: cannot load competition map.pgm\n");
    exit(EXIT_FAILURE);
  }
  __real_configure(start, beh, NULL, COMPETITION_EXEC_TIME);
}