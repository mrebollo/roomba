# Makefile for Roomba Competition System
#
# This Makefile manages the competition infrastructure, separate from
# the main development Makefile in the project root.

CC = gcc
CFLAGS = -Wall -Wextra -lm -Wno-unused-result -I../tools
RUNNER = runner
TEAMS_DIR = teams
LIB_DIR = lib
RESULTS_DIR = results

# Default target: build everything
all: runner score myscore lib maps-ready

# Build competition runner
$(RUNNER): runner.c
	$(CC) runner.c $(CFLAGS) -o $(RUNNER)
	@echo "[OK] Competition runner compiled successfully"

# Debug build for Runner with AddressSanitizer
debug-asan: CFLAGS += -fsanitize=address -g -O1 -fno-omit-frame-pointer
debug-asan: clean $(RUNNER)

# Build scoring calculator (organizer tool)
score: score.c ../tools/libscore.o
	$(CC) score.c ../tools/libscore.o $(CFLAGS) -o score
	@echo "[OK] Scoring calculator compiled successfully"

# Build participant scoring tool (from tools/)
myscore:
	@$(MAKE) -C ../tools myscore validate
	@mkdir -p $(LIB_DIR)
	@cp ../tools/myscore .
	@cp ../tools/myscore ../tools/scoring.conf $(LIB_DIR)/
	@echo "[OK] Participant scoring tool copied from tools/"

# Debug build for Scoring with AddressSanitizer
score-asan: CFLAGS += -fsanitize=address -g -O1 -fno-omit-frame-pointer
score-asan: clean
	$(CC) score.c ../tools/libscore.c $(CFLAGS) -o score
	@echo "[OK] Built score with AddressSanitizer"

# Build scoring library (in tools/)
# Explicit dependency on source files ensures 'make' checks timestamps correcty
../tools/libscore.o: ../tools/libscore.c ../tools/libscore.h
	@$(MAKE) -C ../tools libscore.o
	@echo "[OK] Scoring library verified in tools/"

# Check if library exists
check-lib:
	@if [ ! -f $(LIB_DIR)/simula.o ]; then \
		echo "Error: $(LIB_DIR)/simula.o not found; run make"; exit 1; \
	else \
		echo "[OK] Competition library exists"; \
	fi

# Build the competition library from project root
lib: $(LIB_DIR)/simula.o sync-headers

SIM_SOURCES = simula sim_robot sim_visual sim_io sim_world sim_stats
SIM_OBJECTS = $(addprefix $(LIB_DIR)/build/,$(addsuffix .o,$(SIM_SOURCES)))

$(LIB_DIR)/build/%.o: ../%.c ../simula.h ../simula_internal.h
	@mkdir -p $(LIB_DIR)/build
	$(CC) -Wall -Wextra -Wno-unused-result -c $< -o $@

$(LIB_DIR)/simula.o: $(SIM_OBJECTS)
	$(CC) -r $^ -o $@

../tools/generate: ../tools/generate.c ../sim_world.c ../sim_world_api.c ../sim_world_api.h
	@$(MAKE) -C ../tools generate

DEFAULT_MAPS = noobs.pgm random1.pgm random3.pgm random5.pgm walls1.pgm walls2.pgm walls3.pgm walls4.pgm
maps-ready: ../tools/generate
	@mkdir -p maps
	@missing=0; for map in $(DEFAULT_MAPS); do [ -f maps/$$map ] || missing=1; done; \
	if [ $$missing -eq 1 ]; then \
		tmp=$$(mktemp -d) || exit 1; \
		trap 'rm -rf "$$tmp"' EXIT HUP INT TERM; \
		(cd "$$tmp" && "$(abspath ../tools/generate)") || exit 1; \
		for map in $(DEFAULT_MAPS); do \
			[ -f maps/$$map ] || cp "$$tmp/maps/$$map" maps/ || exit 1; \
		done; \
	fi

# Sync headers from project root
sync-headers:
	@echo "Syncing headers from project root..."
	@mkdir -p $(LIB_DIR)
	@cp ../simula.h $(LIB_DIR)/
	@cp ../simula_internal.h $(LIB_DIR)/
	@echo "[OK] Headers synced"

# Test compile a single team
test: lib
	@if [ -z "$(TEAM)" ]; then \
		echo "Error: Please specify TEAM=name"; \
		echo "Example: make test TEAM=team01"; \
		exit 1; \
	fi
	@echo "Testing compilation for team: $(TEAM)"
	@cd $(TEAMS_DIR)/$(TEAM) && \
		$(CC) -I../../lib main.c ../../lib/simula.o \
		../../simula_comp.c -Wl,--wrap=configure -lm -o roomba
	@echo "[OK] Team $(TEAM) compiled successfully"

# Run the competition
run: all
	@echo "Starting competition..."
	@mkdir -p $(RESULTS_DIR)
	./$(RUNNER) $(TEAMS_DIR)
	@echo "[OK] Competition completed"

# Run competition and archive results with timestamp
run-archived: run
	@TIMESTAMP=$$(date +%Y%m%d_%H%M%S); \
	ARCHIVE_DIR=$(RESULTS_DIR)/run_$$TIMESTAMP; \
	mkdir -p $$ARCHIVE_DIR; \
	mv stats.csv $$ARCHIVE_DIR/ 2>/dev/null || true; \
	mv ranking.txt $$ARCHIVE_DIR/ 2>/dev/null || true; \
	ln -sf run_$$TIMESTAMP $(RESULTS_DIR)/latest; \
	echo "[OK] Results archived to $$ARCHIVE_DIR"

# Initialize competition environment
init: all
	@mkdir -p $(TEAMS_DIR) $(LIB_DIR) $(RESULTS_DIR) maps scripts logs
	@echo "[OK] Competition environment initialized"

# Clean competition files
clean:
	rm -f $(RUNNER) score myscore libscore.o
	rm -f $(TEAMS_DIR)/*/roomba
	rm -f $(TEAMS_DIR)/*/config.txt
	rm -f stats.csv ranking.txt
	@echo "[OK] Cleaned competition artifacts"

# Deep clean: also remove library and results
clean-all: clean
	rm -f $(LIB_DIR)/simula.o
	rm -rf $(LIB_DIR)/build
	rm -rf $(RESULTS_DIR)/*
	@echo "[OK] Deep clean completed"

# Help
help:
	@echo "Roomba Competition System - Available targets:"
	@echo ""
	@echo "  make              - Build tools and library; prepare default maps"
	@echo "  make runner       - Build competition runner"
	@echo "  make score        - Build scoring calculator (organizer)"
	@echo "  make myscore      - Build scoring tool (participants)"
	@echo "  make lib          - Build competition library from root"
	@echo "  make sync-headers - Sync headers from project root"
	@echo "  make run          - Run full competition"
	@echo "  make run-archived - Run and archive results with timestamp"
	@echo "  make test TEAM=teamXX - Test compile a single team"
	@echo "  make init         - Initialize directory structure"
	@echo "  make clean        - Remove generated files"
	@echo "  make clean-all    - Deep clean (includes library)"
	@echo ""
	@echo "Organizer workflow:"
	@echo "  1. make lib       - Build competition library (once)"
	@echo "  2. make           - Build runner and score calculator"
	@echo "  3. ./runner       - Run competition, generates stats.csv"
	@echo "  4. ./score        - Calculate rankings from stats.csv"
	@echo ""
	@echo "Participant workflow:"
	@echo "  1. Edit main.c    - Modify robot behavior"
	@echo "  2. make run       - Test your robot"
	@echo "  3. ./myscore      - Check your score"
	@echo "  4. Iterate!"
	@echo ""
	@echo "Directory structure:"
	@echo "  teams/     - Participant source code (main.c + stats.csv)"
	@echo "  lib/       - Competition library (simula.o)"
	@echo "  maps/      - Official competition maps"
	@echo "  results/   - Generated rankings and scores"
	@echo "  logs/      - Execution logs per team/map/run"
	@echo "  results/   - Competition results by timestamp"
	@echo "  scripts/   - Auxiliary scripts"

.PHONY: all debug-asan myscore score-asan check-lib lib sync-headers maps-ready test run run-archived init clean clean-all help
