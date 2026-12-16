# Mapas de competición

Los ocho mapas predeterminados son `noobs.pgm`, `random1.pgm`, `random3.pgm`, `random5.pgm` y `walls1.pgm` a `walls4.pgm`. Los mapas aleatorios usan densidades nominales del 1 %, 3 % y 5 %; los de muros tienen de uno a cuatro muros.

## Generación

Desde la raíz del proyecto:

```sh
make tools
./tools/generate
```

El generador crea diez archivos en `maps/` **del directorio de trabajo actual**: los ocho anteriores más `mixed1.pgm` y `mixed2.pgm`. Genera contenido aleatorio y sobrescribe los archivos del mismo nombre: guarda copias antes de ejecutarlo. Si se ejecuta desde otro directorio, el destino cambia.

`make arena` desde la raíz o `make` desde `competition/` genera los mapas predeterminados que falten aquí, sin sobrescribir los existentes. No copia los mapas mixtos ni utiliza los mapas de la raíz.

Para preparar manualmente los ocho sin sobrescribirlos, tras generar los mapas desde la raíz y comprobar que existe `competition/maps/`:

```sh
for map in noobs random1 random3 random5 walls1 walls2 walls3 walls4; do
    cp -n "maps/$map.pgm" "competition/maps/$map.pgm"
done
```

Para sustituir uno existente, copia expresamente el archivo elegido tras guardar la versión anterior. Cambiar los mapas de la raíz no actualiza automáticamente los de competición.

## Selección y comprobación

El runner lee `maps_dir` y `maps_count` de `competition/runner.conf`. Ordena alfabéticamente los archivos `.pgm` y selecciona hasta `maps_count`. Si hay menos, utiliza los encontrados. Al configurar el simulador se carga el mapa seleccionado; consulta la [guía del organizador](../ORGANIZER_GUIDE.md).

Para inspeccionar un mapa, desde la raíz, compila las herramientas con `make tools` y ejecuta `./tools/viewmap competition/maps/noobs.pgm`. Conserva los archivos oficiales sin modificarlos durante una evaluación.
