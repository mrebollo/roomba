#include "libscore.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void check_close(float actual, float expected) {
  if (fabsf(actual - expected) > 0.001f) {
    fprintf(stderr, "Expected %.6f, got %.6f\n", expected, actual);
    abort();
  }
}

int main(int argc, char **argv) {
  assert(argc == 3);
  scoring_config_t config;
  scoring_default_config(&config);
  map_result_t *results = NULL;
  int count = -1;
  assert(scoring_load_stats_alloc(argv[1], &results, &count));
  assert(count == 160);
  for (int i = 0; i < count; i++)
    scoring_calculate_map(&results[i], &config);

  team_score_t team;
  scoring_aggregate_team(results, count, &team, &config);
  assert(team.num_maps == 160);
  assert(team.num_crashes == 60);
  check_close(team.avg_coverage, 62.5f);
  check_close(team.avg_dirt_efficiency, 62.5f);
  check_close(team.avg_battery_conservation, 62.5f);
  check_close(team.avg_movement_quality, 62.5f);
  check_close(team.consistency_score, 0.0f);
  check_close(team.total_score, 0.0f);

  scoring_aggregate_team(results, 100, &team, &config);
  assert(team.num_maps == 100 && team.num_crashes == 0);
  check_close(team.avg_coverage, 100.0f);
  check_close(team.consistency_score, 100.0f);
  check_close(team.total_score, 113.0f);
  scoring_aggregate_team(results, 101, &team, &config);
  assert(team.num_maps == 101 && team.num_crashes == 1);
  check_close(team.consistency_score, 100.0f - 5000.0f / 101.0f);
  scoring_aggregate_team(results, 1, &team, &config);
  check_close(team.consistency_score, 100.0f);
  scoring_aggregate_team(results, 0, &team, &config);
  assert(team.num_maps == 0 && team.name[0] == '\0');
  free(results);

  map_result_t fixed[160];
  assert(scoring_load_stats(argv[1], fixed, &count, 160) && count == 160);
  assert(!scoring_load_stats(argv[1], fixed, &count, 100) && count == 0);
  assert(!scoring_load_stats(argv[1], NULL, &count, 0) && count == 0);
  assert(scoring_load_stats_alloc(argv[2], &results, &count));
  assert(count == 160 && strcmp(results[0].team_name, "me") == 0);
  free(results);
  puts("libscore limit tests passed");
  return 0;
}