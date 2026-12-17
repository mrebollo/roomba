# Guía del organizador

## Preparación

Prepara el sistema con `make arena` desde la raíz, o `make` desde `competition/`: se compilan `tools/generate`, `tools/validate`, `tools/myscore`, `runner`, `score` y la biblioteca, y se completan los ocho mapas por defecto que falten sin sobrescribir los existentes. Después se prueban equipos con `runner --test --team=...`, se ejecuta `make run` y se calcula la clasificación con `./score`.

Se necesitan GNU Make, GCC, GNU ld y `timeout` de GNU coreutils. Desde la raíz:

```sh
make arena
```

Para validación independiente, `validate` usa la biblioteca normal de la raíz: créala con `make lib` si es necesaria. La validación no sustituye la revisión de las entregas.

Prepara los mapas siguiendo [maps/README.md](maps/README.md). El generador crea diez en el `maps/` del directorio actual y sobrescribe archivos homónimos. Los ocho predeterminados son `noobs`, `random1`, `random3`, `random5`, `walls1` a `walls4`. `make` solo añade los que falten; verifica los archivos seleccionados antes de ejecutar.

## Entregas y configuración

Coloca cada entrega en `competition/teams/<equipo>/main.c`. El runner descubre carpetas que contienen ese archivo y compila cada equipo. Evita espacios o caracteres especiales en nombres y rutas, pues se interpolan en comandos de shell.

Desde `competition/`, la configuración incluida en `runner.conf` indica ocho mapas, 20 repeticiones, 2000 ticks y 30 segundos, con `maps_dir = maps` y `logs_dir = logs`. El runner ordena alfabéticamente los archivos `.pgm` y selecciona hasta `maps_count`; deja únicamente los mapas deseados si hay más que el límite. Las rutas y los comandos de esta guía suponen que el directorio de trabajo es `competition/`.

Para usar únicamente mapas personalizados, crea otro directorio y configura `maps_dir` con su ruta relativa a `competition/`. De lo contrario, `make run` vuelve a preparar los mapas predeterminados que falten en `maps/`.

El runner aplica `max_ticks` al configurar el simulador, carga el mapa elegido y limita el proceso con `timeout` de GNU. No ejecuta la función de finalización del equipo, para evitar visualizaciones interactivas.

## Ejecución

Desde `competition/`:

```sh
./runner --test --team=team01
make run
./score
```

`--team=team01` filtra por nombre de carpeta; `--test` establece un mapa y una repetición y limita la ejecución a cinco segundos. `make run` ejecuta todos los equipos; `./score` debe ejecutarse por separado. Sin esos overrides, se prevén hasta 160 intentos por equipo si hay ocho mapas disponibles.

Cada ejecución de `runner`, incluso con `--test`, reinicializa el `stats.csv` central y las estadísticas de los equipos procesados. No reanuda ni salta trabajo anterior. Guarda previamente los resultados y registros que necesites: los logs con el mismo nombre también se sobrescriben. El modo `--dry-run` tampoco es inocuo para los archivos de estadísticas/configuración; no lo uses como salvaguarda.

## Resultados y diagnóstico

- `logs/<equipo>_map<índice>_run<repetición>.stdout` y `.stderr`: salida por intento. Los índices empiezan en cero.
- `runner_experiments.log`: registro acumulado de estado y nombre del mapa seleccionado.
- `teams/<equipo>/stats.csv`: estadísticas locales producidas por el programa. El runner consolida sus filas en `competition/stats.csv`.
- `ranking.txt` en `competition/`: resumen del runner ordenado por media de celdas visitadas. `Runs` indica las ejecuciones registradas; las ejecuciones fallidas cuentan como filas de cero en las medias. **No** es el ranking ponderado.
- `results/ranking.txt` y, si `generate_csv = yes`, `results/scores.csv`: resultados de `./score`.

Comprueba compilación, número de filas y registros antes de publicar. Cada ejecución fallida deja una fila de ceros; revisa los logs para conocer su causa. Los cálculos y limitaciones están en [RULES.md](RULES.md).

Para evaluar de nuevo un solo equipo, guarda primero el CSV central y después usa `./runner --team=team01`; esto crea un CSV nuevo, no actualiza ni reanuda el anterior. No ejecutes varias instancias simultáneamente sobre los mismos archivos.

## Distribución y referencia

`make dist` desde la raíz prepara el paquete de práctica; consulta [STANDALONE_GUIDE.md](STANDALONE_GUIDE.md). Las fórmulas están implementadas en `tools/libscore.c`; la configuración oficial está en `scoring.conf`. Anuncia cualquier cambio de configuración antes de evaluar y conserva una copia junto con mapas, estadísticas y resultados.
