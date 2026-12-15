/**
 * @file generate.c
 * @brief Test map generator for Roomba simulator
 *
 * Generates various maps with different configurations.
 * All maps include random base positions on walls.
 *
 * Compilation:
 *   make tools (from root)
 *
 * Usage:
 *   ./tools/generate
 */

#include "../sim_world_api.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <time.h>

/**
 * @brief Map generator main function
 *
 * Creates several test maps with different obstacle and dirt configurations,
 * and saves them to the 'maps' directory.
 *
 * @return 0 on OK, 1 on error
 */
int main(void) {
  srand(time(NULL));

  // Crear directorio maps si no existe
  struct stat st = {0};
  if (stat("maps", &st) == -1) {
    if (mkdir("maps", 0755) != 0) {
      fprintf(stderr, "Error: Cannot create 'maps' directory\n");
      return 1;
    }
  }

  printf("Generating test maps with random bases...\n\n");

  map_t *m = map_create();
  if (!m) {
    fprintf(stderr, "Error: Cannot create map structure\n");
    return 1;
  }

  int success = 1;

  // Mapa 1: Sin obstáculos, solo suciedad
  printf("Map 1: No obstacles...\n");
  map_generate(m, WORLDSIZE, WORLDSIZE, 50, 0);
  if (map_save(m, "maps/noobs.pgm") != 0)
    success = 0;

  // Mapas 2-4: Obstáculos dispersos con diferentes densidades
  printf("Map 2: Random obstacles (low density)...\n");
  map_generate(m, WORLDSIZE, WORLDSIZE, 50, 0.01);
  if (map_save(m, "maps/random1.pgm") != 0)
    success = 0;

  printf("Map 3: Random obstacles (medium density)...\n");
  map_generate(m, WORLDSIZE, WORLDSIZE, 50, 0.03);
  if (map_save(m, "maps/random3.pgm") != 0)
    success = 0;

  printf("Map 4: Random obstacles (high density)...\n");
  map_generate(m, WORLDSIZE, WORLDSIZE, 50, 0.05);
  if (map_save(m, "maps/random5.pgm") != 0)
    success = 0;

  // Mapas 5-8: Con muros (1-4 muros de la misma orientación)
  for (int i = 1; i <= 4; i++) {
    char filename[64];
    printf("Map %d: %d wall(s)...\n", i + 4, i);
    snprintf(filename, sizeof(filename), "maps/walls%d.pgm", i);
    map_generate(m, WORLDSIZE, WORLDSIZE, 50, (float)i);
    if (map_save(m, filename) != 0)
      success = 0;
  }

  // Mapas 9-10: Muros y obstáculos dispersos, sin restricciones adicionales
  printf("Map 9: 1 wall and random obstacles (1%%)...\n");
  if (map_generate_mixed(m, WORLDSIZE, WORLDSIZE, 50, 1, 0.01f) != 0 ||
      map_save(m, "maps/mixed1.pgm") != 0)
    success = 0;

  printf("Map 10: 2 walls and random obstacles (3%%)...\n");
  if (map_generate_mixed(m, WORLDSIZE, WORLDSIZE, 50, 2, 0.03f) != 0 ||
      map_save(m, "maps/mixed2.pgm") != 0)
    success = 0;

  map_destroy(m);

  if (success) {
    printf("\nMap generation complete\n");
    printf("  All maps have random base positions on walls.\n");
    return 0;
  } else {
    fprintf(stderr, "\nError: Some maps could not be saved.\n");
    return 2;
  }
}