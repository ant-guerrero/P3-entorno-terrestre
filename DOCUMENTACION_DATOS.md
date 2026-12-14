# Datos y procedencia

Los notebooks se ejecutan con los archivos locales de `datos/` y con la
referencia de Kyoto descrita más abajo. Los JSON de procedencia conservan
las fuentes, versiones y huellas de los productos preparados.

## Notebook 1: magnetómetros y Dst

- `datos/magnetometros/{her,hon,kak,sjg}/`: observaciones de un minuto en
  formato IAGA-2002 de octubre de 2024 para Hermanus, Honolulu, Kakioka y
  San Juan. El notebook obtiene H de las componentes reportadas por cada
  estación y transforma los valores de relleno en datos ausentes.
- `preparacion/comprobacion-octubre/kyoto-dst-provisional-202410.txt`:
  Dst provisional de Kyoto, utilizado solo al final para comparar con el
  índice docente reconstruido en el notebook.

El notebook usa los cinco días tranquilos de octubre identificados en el
material GFZ de preparación. La media de las perturbaciones de las cuatro
estaciones es una aproximación docente; no reproduce el algoritmo oficial
ni convierte el resultado en Dst.

## Notebooks 2 y 3: ionosfera y electrones

- `datos/entorno/`: series TEC, foF2, electrones GOES-16 y productos
  horarios preparados para la comparación y la síntesis.
- `datos/contexto/`: datos de septiembre y octubre de 2024 usados en la
  simulación de decisión temporal, los perfiles y los mapas TEC JPL.
- `datos/entorno/procedencia.json`,
  `datos/entorno/procedencia_tec_jpl.json` y
  `datos/contexto/procedencia_contexto.json`: identificadores y procedencia
  de los productos preparados.

Las fuentes incluyen INTERMAGNET/BGS, el centro GFZ para la actividad
geomagnética, Kyoto WDC para Dst, Madrigal y JPL para TEC, GIRO/DIDBase y
NICT para foF2, y NOAA/NCEI para GOES-16 MPS-HI. Los archivos de
procedencia documentan las versiones y transformaciones concretas.

## Alcance y limitaciones

Los datos históricos se prepararon después de los episodios. La simulación
de un corte temporal no demuestra que esas mismas versiones estuvieran
disponibles en tiempo real. Los filtros de TEC, foF2 y electrones son
exploratorios; sus huecos no equivalen a ausencia física de la señal.
Consulta las condiciones de uso de cada fuente antes de redistribuir los
datos o sus resultados.
