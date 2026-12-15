# Competition Maps

Mapas oficiales para la competición de Roombas.

## Mapas disponibles

Los mapas se rotan automáticamente durante la competición (8 mapas × 20 repeticiones = 160 rondas por equipo).

### Configuración actual

La configuración se lee de `runner.conf`: `maps_count = 8`, `reps_per_map = 20` y `maps_dir = maps`. El runner selecciona hasta 8 archivos `.pgm` según el orden de lectura del directorio y después los ordena alfabéticamente. Si hay más de 8, no está garantizado qué archivos se seleccionan; para elegirlos, deja únicamente los mapas deseados en este directorio.

## Generación de mapas

Para generar nuevos mapas oficiales:

```bash
# Desde el directorio raíz del proyecto
cd maps
make  # O: gcc generate.c -o generate -lm
./generate

# Esto genera 10 mapas diferentes:
# - noobs.pgm (sin obstáculos)
# - random1.pgm, random3.pgm, random5.pgm (obstáculos dispersos)
# - walls1.pgm, walls2.pgm, walls3.pgm, walls4.pgm (muros)
# - mixed1.pgm (1 muro y 1% de obstáculos dispersos)
# - mixed2.pgm (2 muros y 3% de obstáculos dispersos)
```

## Seleccionar mapas para competición

Copia los mapas deseados a este directorio:

```bash
# Mapas utilizados por la configuración actual
```

## Formato de mapas

Los mapas usan formato PGM (Portable Gray Map):

```
P2
50 50
255
# ... valores de píxeles ...
```

**Valores especiales:**
- `255` = Pared
- `0` = Espacio vacío
- `1-254` = Cantidad de suciedad en la celda

## Visualizar mapas

Para ver un mapa antes de usarlo:

```bash
# Convertir a PNG (requiere ImageMagick)
convert map0.pgm map0.png
open map0.png

# O usar el visor del proyecto
cd ../maps
make viewmap
./viewmap ../competition/maps/map0.pgm
```

## Configuración en competition_ext.h

El número de mapas debe coincidir con la definición:

```c
#define COMP_MAPS_COUNT 4  // Número de mapas en este directorio
```

Si cambias el número de mapas, actualiza esta constante en `competition_ext.h`.

## Validación de mapas

Para asegurar que un mapa es válido:

1. **Debe tener base del robot** (marcada con 'B' o 'o')
2. **Debe tener bordes de paredes** completos
3. **Debe tener suciedad** (celdas con valores 1-254)
4. **Tamaño recomendado**: 50×50 celdas

## Mapas personalizados

Puedes crear mapas manualmente editando archivos PGM o usando el generador:

```c
// Ver maps/generate.c para el código de generación
// Personaliza densidad de obstáculos, cantidad de suciedad, etc.
```

---

**Nota**: Los equipos NO deben tener acceso a estos mapas antes de la competición para evitar sobre-optimización.
