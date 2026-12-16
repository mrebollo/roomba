# Sistema de competición Roomba

Documentación: [guía del organizador](ORGANIZER_GUIDE.md), [reglas y puntuación](RULES.md), [mapas](maps/README.md) y [guía del participante](STANDALONE_GUIDE.md).

## Inicio rápido

Desde la raíz, ejecuta `make arena`, o ejecuta `make` desde este directorio. Se compilan `tools/generate`, `tools/validate`, `tools/myscore`, `runner`, `score` y la biblioteca de competición. Si falta alguno de los ocho mapas por defecto en `competition/maps/`, se genera sin sobrescribir los existentes. El generador produce diez mapas en `maps/` relativo a su directorio de trabajo; solo ocho son predeterminados para la competición.

Coloca cada entrega en `teams/<equipo>/main.c` y, desde `competition/`, ejecuta:

```sh
./runner --test --team=team01  # una prueba del equipo
make run                       # todos los equipos
./score                        # clasificación ponderada
```

El runner fuerza el mapa seleccionado al configurar el simulador, aplica `max_ticks` y limita cada proceso con `timeout` de GNU. `runner.conf` configura mapas, repeticiones, límites y directorios. Los registros de salida y errores se guardan por equipo, mapa y repetición; las estadísticas se consolidan en `stats.csv` y `score` escribe `results/ranking.txt` y, si está activado, `results/scores.csv`. No hay reanudación automática: conserva copias antes de una nueva ejecución.

Un fallo sin fila en el CSV no se puntúa automáticamente como cero. Revisa las limitaciones en [reglas](RULES.md) antes de publicar resultados.
