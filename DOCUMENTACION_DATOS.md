# Datos y procedencia

Los notebooks se ejecutan con los archivos locales de `datos/` y con la
referencia de Kyoto descrita más abajo. Los JSON de procedencia conservan
las fuentes, versiones y huellas de los productos preparados.

## Parte A: magnetómetros y Dst

- `datos/magnetometros/{her,hon,kak,sjg}/`: observaciones de un minuto en
  formato IAGA-2002 de octubre de 2024 para Hermanus, Honolulu, Kakioka y
  San Juan. El notebook obtiene H de las componentes reportadas por cada
  estación y transforma los valores de relleno en datos ausentes.
- `preparacion/comprobacion-octubre/kyoto-dst-provisional-202410.txt`:
  Dst provisional de Kyoto, utilizado solo al final para comparar con el
  índice docente reconstruido en el notebook.

El notebook usa los cinco días más tranquilos de octubre de la
[lista oficial de GFZ para 2024](https://datapub.gfz-potsdam.de/download/10.5880.Kp.0001/Quiet_Disturbed_Days/QD_days2024.txt).
La referencia se promedia con los cinco días y sus huecos interiores se
interpolan linealmente, sin extrapolar en los extremos.
La selección es relativa a cada mes. Según los
[criterios de GFZ](https://www.gfz.de/en/section/geomagnetism/data-products-services/kp-index/q/d-days-1),
una A señala un día con $A_p > 6$; una K señala un día con $A_p \leq 6$,
pero al menos un valor de $K_p > 3$ o al menos dos de $K_p > 2+$.
Ambas letras advierten de que el día no fue realmente tranquilo.
La media de las perturbaciones de las cuatro
estaciones es una aproximación docente; no reproduce el algoritmo oficial
ni convierte el resultado en Dst.

## Partes B y C: ionosfera y electrones

- `datos/entorno/`: series TEC, foF2, electrones GOES-16 y productos
  horarios preparados para la comparación y la síntesis.
- `datos/contexto/`: datos de septiembre y octubre de 2024 usados en las
  comparaciones retrospectivas, los perfiles y los mapas TEC JPL.
- `datos/entorno/procedencia.json`,
  `datos/entorno/procedencia_tec_jpl.json` y
  `datos/contexto/procedencia_contexto.json`: identificadores y procedencia
  de los productos preparados.

Las fuentes incluyen INTERMAGNET/BGS, el centro GFZ para la actividad
geomagnética, Kyoto WDC para Dst, Madrigal y JPL para TEC, GIRO/DIDBase y
NICT para foF2, y NOAA/NCEI para GOES-16 MPS-HI. Los archivos de
procedencia documentan las versiones y transformaciones concretas.

## Alcance y limitaciones

Los datos históricos se prepararon después de los episodios. Los perfiles
de referencia son exploratorios y no establecen por sí solos anomalías
validadas. Los filtros de foF2 y electrones son exploratorios; sus huecos no
equivalen a ausencia física de la señal.
Consulta las condiciones de uso de cada fuente antes de redistribuir los
datos o sus resultados.
