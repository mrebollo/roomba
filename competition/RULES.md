# Reglas y cálculo de la competición Roomba

## Evaluación

La configuración distribuida evalúa cada entrega con ocho mapas (`noobs`, `random1`, `random3`, `random5`, `walls1` a `walls4`) y 20 repeticiones por mapa: 160 intentos por equipo. Se aplican `max_ticks = 2000` y `timeout_seconds = 30`: el runner fuerza el mapa seleccionado al configurar el simulador y usa `timeout` de GNU para limitar el tiempo real. Consulta [ORGANIZER_GUIDE.md](ORGANIZER_GUIDE.md) antes de utilizar los resultados. El runner no reanuda una evaluación anterior.

## Métricas por fila

`score` y `myscore` emplean `tools/libscore.c`. Cada fila válida del CSV representa estadísticas de una ejecución. Con los valores efectivos de `competition/scoring.conf` y los factores internos, las métricas son:

| Métrica | Fórmula | Caso especial | Peso |
|---|---|---|---:|
| Cobertura | `100 * cell_visited / cell_total` | 0 si `cell_total <= 0`; máximo 100 | 30 % |
| Eficiencia de limpieza | `100 * dirt_cleaned / bat_total` | 0 si `bat_total <= 0`; sin límite superior | 35 % |
| Conservación de batería | `100 * bat_mean / 1000` | máximo 100 | 20 % |
| Calidad de movimiento | `100 * (1 - bumps / (forward + turn + bumps))` | 0 si el denominador no es positivo; mínimo 0 | 15 % |

La eficiencia relaciona suciedad con batería consumida, no con la suciedad total. La calidad incluye giros en el denominador. Los factores internos 100 y 1000 no se leen desde el archivo de configuración.

## Agregación y bonificaciones

Para cada equipo, se calcula la media aritmética de cada métrica sobre las filas incluidas. La puntuación base es:

```text
base = 0.30 * media_cobertura + 0.35 * media_eficiencia
     + 0.20 * media_batería + 0.15 * media_movimiento
```

La consistencia es `max(0, 100 - 5 * media_desviaciones)`, donde `media_desviaciones` es la media de las desviaciones estándar **poblacionales** de las cuatro métricas entre las filas. Con una fila, cada desviación es cero.

Con la configuración distribuida se agregan:

- **+5 de completitud** si ninguna fila activa el indicador heurístico de fallo descrito abajo y el equipo no tiene ejecuciones fallidas. No exige alcanzar un umbral de cobertura o limpieza.
- **+3 de movimiento** si la calidad de movimiento media es **mayor o igual que 90**.
- **+5 de consistencia** si la consistencia es **mayor o igual que 70**.

El resultado se limita inferiormente a cero, pero no tiene límite superior: la eficiencia y las bonificaciones pueden llevarlo por encima de 100. Las bonificaciones se aplican al agregado del equipo, no a cada ejecución antes de promediar.

### Fallos de ejecución

Cada ejecución que no deja estadísticas válidas (crash, error, timeout o salida sin datos) se registra en `stats.csv` como **fila de ceros**. Esa fila puntúa cero en cobertura, limpieza, batería y movimiento, y entra en la media del equipo. Un equipo con fallos registrados **no recibe el bono de completitud**. `score` muestra el número de fallos y lo guarda en la columna `failed` de `scores.csv`.

La biblioteca también usa una heurística de «crash»: una fila con `cell_visited == 0` y `bat_total > 0` no añade el bono de completitud y resta 10 por fila marcada con la configuración distribuida. Esta heurística no sustituye a la fila de ceros y puede marcar otras situaciones; los logs de cada ejecución permiten revisar la causa.

El código actual de `score` carga dinámicamente las filas válidas y las agrega por equipo, sujeto a memoria disponible y al límite `INT_MAX`. `myscore` tiene capacidad para 100 filas y devuelve error si se supera. Las líneas mal formadas se omiten. Por tanto, el número mostrado como `Maps` es un número de filas incluidas, no una garantía de que estén presentes todas las ejecuciones previstas.

## Configuración efectiva

Las claves leídas por la biblioteca son `coverage`, `dirt_efficiency`, `battery_conservation`, `movement_quality`, `completion_bonus`, `low_bumps_bonus`, `consistency_bonus`, `crash_penalty`, `consistency_threshold`, `movement_quality_threshold`, `generate_csv` y `verbose`. Las secciones son informativas; se usa el nombre de la clave. Los valores incluidos son 30/35/20/15, bonos 5/3/5, penalización heurística 10 y consistencia 70. `movement_quality_threshold` no figura en el archivo distribuido: se usa el valor interno 90. `low_bumps_threshold` no se interpreta. Si falta el archivo, la consistencia usa el valor interno 40 en lugar de 70.

`./score` carga `scoring.conf` y `stats.csv` desde el directorio actual; admite `--config archivo` y `--stats archivo`. Genera `results/ranking.txt` y, con `generate_csv = yes`, `results/scores.csv`. Ordena por puntuación total descendente; **no implementa criterios adicionales de desempate**. El resumen `ranking.txt` del runner es distinto: muestra medias por ejecución registrada, incluidos los fallos como filas de cero, y se ordena por media de celdas visitadas.

## Entrega y conducta

Coloca un `main.c` por equipo bajo `teams/<equipo>/`; debe compilar con la API del simulador. Las restricciones adicionales de bibliotecas, acceso a archivos y conducta deben comunicarse por el organizador y revisarse por separado: las herramientas no garantizan su aplicación automática. Consulta [STANDALONE_GUIDE.md](STANDALONE_GUIDE.md) para practicar y [ORGANIZER_GUIDE.md](ORGANIZER_GUIDE.md) para el procedimiento y las salidas.

## Movimiento en la cuadrícula

El robot ocupa una celda. `rmb_forward()` puede avanzar a una celda ortogonal o diagonal según su orientación; comprueba la celda de destino. Si está ocupada, activa el bumper y no avanza. No se comprueba una trayectoria continua ni el radio físico, por lo que obstáculos diagonales no necesariamente bloquean el paso por celdas adyacentes libres.
