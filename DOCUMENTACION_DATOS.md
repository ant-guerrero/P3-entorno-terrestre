# P3: procedencia, preparación y diccionario de datos

Este documento describe todos los conjuntos de datos utilizados en los tres
notebooks de P3, sus entradas originales y los productos de comprobación.
Documenta la versión de trabajo de octubre de 2024. Los filtros de ionosfera
y electrones son exploratorios: tener los datos documentados no supone haber
cerrado su selección científica ni revisado los ionogramas.

## 1. Organización y convenciones

Las rutas de este documento son relativas a la carpeta `P3-revisada`.

| Conjunto | Entradas conservadas | Uso actual |
|---|---|---|
| Magnetómetros | `datos/magnetometros/{her,hon,kak,sjg}/`, 31 ficheros diarios por estación | Construcción visible del Dst-docente en el notebook 1 |
| Dst de referencia y días tranquilos | Dst original en `datos/magnetometros/`; versiones Kyoto y lista GFZ en `preparacion/comprobacion-octubre/` | Comparación final del notebook 1 |
| TEC GNSS | Nueve extracciones regionales de Madrigal en `preparacion/comprobacion-octubre/` | `datos/entorno/tec_41N_0E.csv`, notebooks 2 y 3 |
| foF2 EB040 | `preparacion/comprobacion-octubre/EB040-foF2-20241008-17.txt` | `datos/entorno/fof2_EB040.csv`, notebooks 2 y 3 |
| foF2 TO536 | `preparacion/comprobacion-octubre/factor-manual-TO536-2024H.sjis.txt` | Serie comparativa de preparación: `datos/entorno/fof2_TO536.csv` |
| Electrones | Nueve NetCDF científicos GOES-16 en `preparacion/comprobacion-octubre/` | `datos/entorno/electrones_G16_ETel4_E2.csv`, notebooks 2 y 3; la extensión a cinco telescopios está en `electrones_G16_ETel1-5_E2.csv` |
| Malla TEC | Los mismos nueve ficheros de extracción regional de Madrigal | `datos/entorno/tec_malla_12celdas.csv`, comprobación espacial de preparación |
| Magnetismo horario preparado | `preparacion/comprobacion-octubre/dst-comparacion-horaria.csv` | `datos/entorno/magnetismo_horario.csv`, notebook 3 |

Todos los tiempos se interpretan en **UTC**, aunque algunos CSV no incluyen
el sufijo `Z`. El intervalo de ionosfera y electrones es
`[2024-10-08T00:00:00, 2024-10-17T00:00:00)`: el extremo final no se incluye.
El magnetismo conserva todo octubre, necesario para construir la referencia
de días tranquilos.

Los CSV usan coma como separador y punto decimal; `nan` representa un valor
ausente, no cero. No se interpolan huecos. Los decimales largos del CSV son
la representación numérica de la lectura, no una afirmación de precisión
instrumental equivalente.

El exportador [preparar-datos-entorno.py](preparacion/scripts/preparar-datos-entorno.py)
no aplica los filtros exploratorios de foF2 o electrones. En cambio, el
Dst-docente **ya incorpora sus criterios de cobertura**, porque forman parte
de su construcción. Las máscaras del notebook 2 están reproducidas en
[p3_entorno.py](p3_entorno.py) para la composición del notebook 3.
Cada notebook puede ejecutarse sin haber ejecutado los demás.

## 2. Magnetómetros: datos originales de un minuto

### Fuente, formato y columnas

Se han copiado sin modificar los 124 ficheros de la práctica original:
octubre completo de HER (Hermanus), HON (Honolulu), KAK (Kakioka) y
SJG (San Juan). Son datos INTERMAGNET en formato **IAGA-2002**, de tipo
*quasi-definitive* según sus cabeceras; no deben presentarse como definitivos.
La cabecera identifica observatorio, coordenadas geodésicas, componentes,
cadencia y condiciones de uso.

Cada fichero `sss202410DDqmin.min` contiene 1440 registros:

| Campo | Significado y unidad |
|---|---|
| `DATE` | Fecha UTC, `AAAA-MM-DD` |
| `TIME` | Hora UTC; estos registros tienen cadencia de un minuto |
| `DOY` | Día del año; 1 de octubre de 2024 corresponde a 275 |
| `SSSH`, si `Reported = HDZF` | Intensidad horizontal H, nT |
| `SSSD`, si `Reported = HDZF` | Declinación D, minutos de arco, **no nT** |
| `SSSX`, si `Reported = XYZF` | Componente norte X, nT |
| `SSSY`, si `Reported = XYZF` | Componente este Y, nT |
| `SSSZ` | Componente vertical Z, nT |
| `SSSF` | Intensidad total F, nT |

`SSS` representa el código del observatorio. HER proporciona HDZF;
HON, KAK y SJG proporcionan XYZF. El lector utiliza H directamente en HER y
calcula `H = sqrt(X² + Y²)` en las otras tres estaciones. D, Z y F no entran
en el índice docente. No se transforma la declinación como si fuera campo.
Los valores de componentes mayores o iguales a 99999 y los no finitos se
tratan como ausentes.

La lectura en [p3_magnetismo.py](p3_magnetismo.py) comprueba número de filas,
fecha, minuto y DOY. Cada estación tiene 44640 minutos. En H se han detectado
0 ausentes en HER, 88 en HON, 0 en KAK y 114 en SJG.

### Referencia tranquila y construcción del Dst-docente

Los cinco días tranquilos son **25, 13, 21, 1 y 2 de octubre de 2024**,
en el orden de clasificación de la
[lista oficial de GFZ](https://datapub.gfz.de/download/10.5880.Kp.0001/Quiet_Disturbed_Days/QD_days2024.txt).
Se conserva como `GFZ-QD_days2024.txt`. La fila mensual contiene días
clasificados, no una serie de medidas de campo; se usan sus cinco primeros
días tranquilos, no los días perturbados.

Para cada estación `s` y minuto UTC del día `m`:

1. Se calcula `H0_s(m)`, media de H en esos cinco días al mismo minuto.
   Se requieren al menos **4 de los 5 valores**; con menos, queda ausente.
2. Se obtiene la perturbación `deltaH_s(d,m) = H_s(d,m) - H0_s(m)`.
3. El índice de un minuto es la media **sin ponderación de las cuatro
   estaciones**, únicamente si las cuatro perturbaciones están presentes.
4. Se calcula la media de cada hora si hay al menos **54 de sus 60 minutos**
   válidos. En caso contrario, se conserva un hueco.

No se rellena la estación que falta ni se permite cambiar el número de
estaciones en la serie principal. Tampoco se aplica corrección por latitud,
ajuste de escala o factor obtenido por comparación con Kyoto.
Es una construcción docente simplificada, **no el algoritmo oficial de Dst**.
Las latitudes geodésicas de las cabeceras no se han usado como sustituto de
latitudes geomagnéticas.

El resultado tiene **741 de 744 horas válidas** en octubre y 214 de 216
entre el 8 y el 16. Su mínimo es aproximadamente **−289,44 nT**, en la hora
11 de octubre de 01:00 a 02:00 UTC. El mínimo provisional de Kyoto es
**−333 nT** en esa misma hora. Las diferencias no se corrigen por ajuste.
El 8 de octubre está entre los días perturbados: no es una referencia
tranquila para interpretar TEC o electrones.

## 3. Dst oficial y producto magnético horario

### Archivos de referencia

Se conservan por separado:

- `datos/magnetometros/dst_original_october_2024.txt`: archivo de la práctica
  original; sus valores coinciden con la versión rápida archivada.
- `preparacion/comprobacion-octubre/kyoto-dst-realtime-202410.txt`:
  [Dst rápido](https://wdc.kugi.kyoto-u.ac.jp/dst_realtime/202410/dst2410.for.request).
- `preparacion/comprobacion-octubre/kyoto-dst-provisional-202410.txt`:
  [Dst provisional](https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/202410/dst2410.for.request),
  usado como referencia de comparación.
- `preparacion/comprobacion-octubre/kyoto-dst-hapi-202410.csv`:
  contraste mediante el servicio [HAPI de Kyoto](https://wdc.kugi.kyoto-u.ac.jp/hapi/info?id=hour_dst).

Los archivos de texto Kyoto son de ancho fijo. El lector comprueba fecha,
31 registros diarios y campo de base igual a cero; extrae los 24 valores
horarios por día en nT. El código 9999 se convierte en ausente.
El campo de estado distingue las versiones rápida y provisional
(`RR` y `PP` en estos archivos). Se permiten líneas vacías y la marca final
`[Created at ...]`; no son observaciones adicionales.
La especificación se conserva en `preparacion/documentacion/AEDst_version_def_v4.pdf`.

El CSV HAPI **no tiene cabecera**: sus tres columnas son tiempo UTC,
Dst en nT y `versionCode`. Los 744 valores coinciden con el provisional
descargado; `versionCode = 10` indica la primera generación provisional.
Sus etiquetas temporales son `HH:29:30`, según la convención del servicio.
Se han encontrado 94 diferencias de 1 nT entre los archivos rápido y
provisional; ambos tienen mínimo de −333 nT. No deben mezclarse sus versiones
sin identificarlas.

### Diccionario de `datos/entorno/magnetismo_horario.csv`

Contiene 744 filas y se obtiene de la tabla de auditoría horaria:

| Columna | Origen y significado |
|---|---|
| `utc` | Inicio de hora de la auditoría + 29 min 30 s, para usar la misma etiqueta que HAPI |
| `Dst_docente_nT` | `student_all4_nT`: media horaria docente con los requisitos anteriores, nT; `nan` si no alcanza la cobertura |
| `minutos_cuatro_estaciones` | `minutes_all4`: número de minutos utilizables simultáneamente en las cuatro estaciones, después de restar sus referencias tranquilas, entre 0 y 60 |
| `Dst_provisional_nT` | Valor horario provisional de Kyoto, nT, sin ajuste |

El cambio de etiqueta temporal no modifica ni interpola los valores:
`01:29:30` identifica aquí el intervalo 01:00–02:00 UTC.

## 4. TEC GNSS: contenido electrónico vertical

### Fuente y extracción

Fuente: [Madrigal/CEDAR](https://cedar.openmadrigal.org/), instrumento **8000**,
producto GPS/GLONASS de TEC vertical, `kindat = 3500`, resolución
**1° × 1° × 5 minutos**, versión de estado **final**.
No es el TEC estimado a partir de un ionograma.

[p3-descargar-tec.py](preparacion/scripts/p3-descargar-tec.py) consulta los
experimentos y selecciona el archivo final de cada día. Solicita únicamente
la región 40–42° N, −1–2° E. No se han descargado los HDF5 globales completos:
se conservan las extracciones de texto y los identificadores de los archivos
servidos. La descarga requiere nombre, correo e institución autorizados;
se suministran por variables de entorno, no se incorporan a los datos.

Los nueve archivos `tec-gnss-202410DD-ebro-region.txt` tienen estas columnas:

| Columnas originales | Significado |
|---|---|
| `YEAR MONTH DAY HOUR MIN SEC` | Seis componentes de fecha y hora UTC |
| `GDLAT GLON` | Etiquetas geográficas de la celda, grados; longitud este positiva |
| `TEC` | Contenido electrónico vertical, TECU |
| `DTEC` | Error de TEC comunicado por el producto, TECU |

Una TECU equivale a **10¹⁶ electrones/m²**. El exportador selecciona
exactamente la celda **41° N, 0° E**, sin promedio espacial adicional.
Es próxima a EB040, pero no coincide con sus coordenadas ni equivale a una
medida puntual de la ionosonda.

### Diccionario de `datos/entorno/tec_41N_0E.csv`

| Columna | Transformación |
|---|---|
| `utc` | Fecha construida con las seis columnas temporales originales |
| `TEC_TECU` | Copia de `TEC` de la celda seleccionada |
| `DTEC_TECU` | Copia de `DTEC` de la misma fila |

Los tiempos originales ya están en el centro de los intervalos
(`00:02:30`, `00:07:30`, etc.): **no se les añaden 150 segundos**.
Hay 2592 filas, 288 por día, a cinco minutos, con TEC y DTEC finitos y no
negativos. La comprobación no equivale a una validación científica completa.

La banda dibujada es `TEC ± DTEC`; no se presenta como un intervalo de
confianza de nivel conocido. DTEC no cuantifica por sí solo la diferencia
de representatividad espacial respecto a la ionosonda.
Los enlaces de cita diarios y los nombres HDF5 exactos están en
[procedencia.json](datos/entorno/procedencia.json), sección `citas_TEC`, y
en `preparacion/comprobacion-octubre/tec-procedencia.json`.

## 5. foF2: ionosonda de Ebro

### Fuente y preparación

Fuente: [GIRO/DIDBase](https://giro.uml.edu/didbase/scaled.php), estación
**EB040, Roquetes/Ebro**, 40,8° N y 0,5° E; instrumento DPS-4D.
Se consulta el intervalo del 8 al 17 de octubre, seleccionando foF2.
Se conserva la respuesta de texto, salvo la línea `# Requested by ...`,
retirada porque contenía la dirección IP del solicitante. No se han cambiado
los registros de observación.

La respuesta contiene `Time`, `CS`, `foF2` y `QD`.

### Diccionario de `datos/entorno/fof2_EB040.csv`

| Columna | Origen y significado |
|---|---|
| `utc` | `Time`, convertido a UTC y conservando los segundos reales, habitualmente `:01`; no se redondea a una malla |
| `CS` | *Autoscaling Confidence Score*: 0–100 para confianza del escalado automático; 999 identifica escalado manual y −1 confianza desconocida |
| `foF2_MHz` | `foF2`, frecuencia crítica de la capa F2, MHz; relacionada con su densidad electrónica máxima, no con toda la columna de electrones |

`QD` no se exporta porque todos sus valores son `//` en esta extracción
auditada; se conserva en el texto original. La simplificación no debe
extenderse a otras descargas sin volver a comprobarlo.
CS no debe interpretarse como una probabilidad calibrada de acierto.

Hay **2528 registros**. La selección exploratoria exige foF2 finita y
positiva, y `80 <= CS <= 100` o `CS == 999`; conserva **1931 registros**.
No se exige tener la misma cadencia que TEC ni se interpolan los huecos.
Se representan puntos sin unir para evitar aparentar continuidad.
Los ionogramas representativos aún deben revisarse: una ausencia no demuestra
desaparición de la capa y CS alto no sustituye la revisión del escalado.

Condiciones: **CC BY-NC-SA 4.0**, reconocimiento al proveedor EB040 y
[Rules of the Road de DIDBase](https://ulcar.uml.edu/DIDBase/RulesOfTheRoadForDIDBase.htm).

## 6. Electrones GOES-16

### Fuente y extracción

Fuente: [NOAA/NCEI, MPS-HI L2 científico de cinco minutos](https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/goes16/l2/data/mpsh-l2-avg5m_science/2024/10/),
instrumento SEISS/MPS-HI de GOES-16. Se conservan nueve NetCDF
`sci_mpsh-l2-avg5m_g16_d202410DD_v2-0-3.nc`.
Los promedios de cinco minutos ya están calculados por NOAA.

Se selecciona **ETel4, canal diferencial E2**, energía efectiva **131,25 keV**.
Las variables diferenciales tienen dimensiones
`(time, telescopes, electron_diff_chans)`; la extracción `[:, 3, 1]`
selecciona todos los tiempos, el cuarto telescopio y el segundo canal,
porque Python indexa desde cero.
El script comprueba la energía y los 288 registros diarios.
No se promedian las cinco direcciones de observación ni se mezclan energías.
La energía efectiva no significa que todas las partículas tengan exactamente
esa energía; este flujo tampoco es integral por encima de 131,25 keV.

### Diccionario de `datos/entorno/electrones_G16_ETel4_E2.csv`

| Columna | Variable original | Significado y transformación |
|---|---|---|
| `utc` | `time` | NOAA expresa el inicio del intervalo en segundos desde 2000-01-01 12:00:00 UTC. Se decodifica y se añaden 150 s para etiquetar su centro |
| `flujo` | `AvgDiffElectronFlux` | Flujo diferencial medio, electrones/(cm²·sr·keV·s), copiado para ETel4/E2 |
| `incertidumbre` | `AvgDiffElectronFluxUncert` | Suma en cuadratura de los errores aleatorio y sistemático comunicada por NOAA, mismas unidades que el flujo; no calculada de nuevo |
| `muestras_validas` | `DiffElectronValidL1bSamplesInAvg` | Número de muestras válidas L1b de un segundo que contribuyen al promedio; 300 en cinco minutos completos |
| `avisos_tiempo_muerto` | `DiffElectronDQFdtcSum` | Número de muestras válidas contribuyentes con aviso de superación del umbral de corrección por tiempo muerto |
| `avisos_fuera_banda` | `DiffElectronDQFoobSum` | Número de muestras válidas contribuyentes con aviso de superación del umbral de contaminación fuera de banda |
| `avisos_error_dinamico` | `DiffElectronDQFerrSum` | Número de muestras válidas contribuyentes con aviso de superación del umbral de error dinámico del producto |

Los avisos son **contadores de muestras, no booleanos del promedio**.
Una muestra puede tener varios avisos: no se suman los tres contadores
como si fueran grupos disjuntos. Los contadores se exportan como decimales
para poder representar también ausentes con `nan`; siguen siendo recuentos.
Los valores enmascarados por el lector NetCDF se convierten en `nan`.
Hay 2592 filas; no se han filtrado, suavizado ni interpolado.

Ejemplo real: la primera fila, `2024-10-08T00:02:30`, representa el intervalo
00:00–00:05 UTC. Su flujo es aproximadamente 3913,16 y su incertidumbre 743,66,
en las unidades anteriores, con 300 muestras válidas y los tres avisos a cero.

### Selección exploratoria y límites

El notebook acepta flujo finito y positivo, `muestras_validas >= 270`
y los tres contadores de avisos iguales a cero. El umbral 270 corresponde al
90 % de 300 muestras posibles. Es un criterio del prototipo, **no una
certificación de calidad ni un umbral oficial de NOAA**.

Se conservan **2305 de 2592 registros**. Uno de los aceptados no tiene
incertidumbre disponible: se mantiene y se marca con una cruz naranja,
sin asignarle error cero. La incertidumbre no forma parte de esta máscara.
El filtro puede excluir preferentemente flujos bajos y sesgar una comparación
de medias filtradas; no demuestra por sí solo un aumento físico.
La gráfica muestra en gris los flujos positivos anteriores al filtro y en
azul la selección; los intervalos rechazados quedan como huecos.

La auditoría inicial también examinó el canal diferencial E4 y el integral
nominal >2 MeV. **No son el contenido de este CSV**.
El filtro estricto rechaza todos los promedios integrales estudiados por
avisos fuera de banda; esto no prueba que todos esos datos sean inutilizables.
Documentación conservada:
`preparacion/documentacion/GOES-R_SEISS_L2_MPS-HI.ReadMe.pdf` y
`GOES16-MPSHI-L1b-full.pdf`, junto a sus extracciones de texto.

## 7. Productos de auditoría y trazabilidad

Todos los archivos siguientes están en `preparacion/comprobacion-octubre/`.
Son material de comprobación, no series adicionales independientes.

### Tablas de diagnóstico

`dst-comparacion-horaria.csv`, 744 filas:

| Columna | Significado |
|---|---|
| `UTC_interval_start` | Inicio UTC de la hora, no la etiqueta central HAPI |
| `student_all4_nT` | Dst-docente principal, exige las cuatro estaciones y al menos 54 minutos |
| `minutes_all4` | Minutos válidos con las cuatro estaciones |
| `student_variable_station_count_nT` | Variante diagnóstica que permite una cantidad variable de estaciones por minuto y exige al menos 54 minutos por hora; **no es la serie principal** |
| `Dst_provisional_nT` | Dst provisional de Kyoto |
| `Dst_original_nT` | Dst del archivo de la práctica original |

`electrones-auditoria.csv`, 12960 filas (2592 tiempos × 5 telescopios),
corresponde al **flujo integral nominal >2 MeV**, no al diferencial E2:

| Columna | Significado |
|---|---|
| `utc` | Inicio del intervalo de cinco minutos; aquí no se desplaza al centro |
| `telescope` | Telescopio 1–5 |
| `flux` | `AvgIntElectronFlux`, electrones/(cm²·sr·s), sin división por keV |
| `valid_samples` | `IntValidL1bSamplesInAvg`, muestras válidas de un segundo |
| `dtc_flagged`, `oob_flagged`, `err_flagged` | `IntDQFdtcSum`, `IntDQFoobSum`, `IntDQFerrSum`: contadores de los mismos tipos de aviso, para el canal integral |
| `exploratory_accept` | Booleano: flujo finito positivo, al menos 270 muestras y los tres contadores a cero |

### Resúmenes, procedencia y figuras

| Archivo | Contenido e interpretación |
|---|---|
| `magnetometros-resumen.json` | Fecha de comprobación, días GFZ, metadatos y ausentes por estación, cobertura, mínimos y máximos, versiones de Dst, revisiones y métricas de comparación |
| `resumen.json` | Auditoría GOES integral por día y telescopio, diferenciales E2/E4 de ETel4, energías, aceptación, incertidumbre relativa y huecos; auditoría diaria de foF2 |
| `tec-resumen.json` | Coordenadas disponibles, número de filas y valores finitos de la celda, mínimos/máximos TEC y mediana/máximo DTEC por día |
| `tec-procedencia.json` | Por día: identificador HDF5 remoto (`file`), URL de cita (`citation`), `kindat`, estado, región solicitada y producto |
| `magnetometros-originales-sha256.json` | Huella SHA-256 por fichero IAGA; comprueba identidad de bytes, no calidad científica |
| `vista-dst-docente-octubre.png`, `vista-candidatos-octubre.png` | Representaciones de diagnóstico, sin nuevas observaciones |

En los resúmenes, `accepted` cuenta registros tras la máscara; `returned`
cuenta registros recibidos; `positive` cuenta valores finitos positivos.
Los flujos, incertidumbres y energías mantienen las unidades del producto
correspondiente. `median_relative_uncertainty` es incertidumbre/flujo,
adimensional. Los huecos se expresan en minutos: en GOES se cuentan
intervalos rechazados consecutivos de cinco minutos; en foF2 se mide
la separación temporal entre puntos aceptados consecutivos, no solo el
tiempo de observaciones rechazadas.
Las métricas magnéticas usan pares disponibles entre el 8 y el 16:
sesgo medio docente menos oficial en nT, RMSE en nT y correlación
adimensional. Sirven para comprobar el prototipo, no para ajustar el índice.

[datos/entorno/procedencia.json](datos/entorno/procedencia.json) reúne intervalo,
transformaciones, citas TEC, URL de servicios y huellas SHA-256 de las
entradas del exportador. No contiene un historial completo de cada servicio.
`preparacion/integridad-archivos.json` registra las huellas de los archivos
de trabajo, excluidos el entorno virtual, las cachés y el propio manifiesto.
Un cambio legítimo en un archivo exige actualizar su huella; una coincidencia
de huellas no valida su interpretación física.

## 8. Reproducción, controles y reconocimiento

La secuencia de comandos y las dependencias están en el [README](README.md).
La auditoría magnética genera su tabla; el exportador genera los cuatro CSV
y su procedencia; después
[validar-entorno.py](preparacion/scripts/validar-entorno.py) comprueba
cobertura, orden temporal, máscaras, límites, huecos, mínimos y huellas.
Los notebooks se ejecutan con datos locales. No se necesita volver a
transmitir identidad a Madrigal ni descargar para analizar esta copia.

La ejecución correcta no sustituye la revisión científica, la comprobación
de ionogramas ni el análisis de sesgos de selección.
TEC mide una columna, foF2 caracteriza el máximo de F2, GOES observa
electrones en órbita geoestacionaria y Dst resume una perturbación magnética:
no son medidas intercambiables ni una coincidencia temporal demuestra
por sí sola causalidad.

Se deben reconocer INTERMAGNET y los observatorios; WDC for Geomagnetism,
Kyoto; GFZ para los días tranquilos
([DOI 10.5880/Kp.0001](https://doi.org/10.5880/Kp.0001), CC BY 4.0);
GIRO y el proveedor EB040; los proveedores de TEC identificados por las
citas Madrigal; y NOAA/NCEI para GOES.
Se conservan las condiciones originales en cabeceras y documentación.
Antes de redistribuir o publicar en Binder hay que revisar las condiciones
de cada producto y completar sus reconocimientos; este documento no concede
una licencia nueva a los datos de terceros.

## 9. Comparación espacial y direccional complementaria

Estos productos amplían la comprobación científica del prototipo. TO536
ya se incorpora a la comparación del notebook 2; la malla regional y las
cinco direcciones GOES permanecen como comprobaciones complementarias.
El script
[analizar-comparaciones-espaciales.py](preparacion/scripts/analizar-comparaciones-espaciales.py)
los vuelve a generar a partir de las extracciones originales y del archivo
NICT conservado.

### Celdas TEC de Madrigal

`datos/entorno/tec_malla_12celdas.csv` tiene 31 104 filas:
12 etiquetas de celda × 2592 épocas, 288 por día entre el 8 y el 16
de octubre. Conserva todos los valores de la región descargada, sin promediar
celdas ni aplicar una máscara adicional.

| Columna | Significado |
|---|---|
| `utc` | Tiempo original del centro del intervalo de cinco minutos, UTC |
| `latitud_celda_N` | Etiqueta de latitud de la celda, grados norte |
| `longitud_celda_E` | Etiqueta de longitud, grados este; valores negativos indican oeste |
| `TEC_TECU` | TEC vertical de la celda, TECU |
| `DTEC_TECU` | Error de TEC comunicado para esa misma celda, TECU |

Las 12 celdas no son 12 ionosondas ni 12 medidas independientes: pertenecen
al mismo producto regional y se calculan con observaciones GNSS compartidas.
En esta extracción todas tienen cobertura temporal completa. Frente a la
celda de referencia 41° N, 0° E, las correlaciones temporales de Pearson de
las otras celdas son altas (`r` entre aproximadamente 0,996 y 0,9984), pero
las diferencias instantáneas no son siempre despreciables. Correlación alta
no es una validación independiente ni significa que las series sean iguales.

### Cinco direcciones electrónicas de GOES-16

`datos/entorno/electrones_G16_ETel1-5_E2.csv` contiene 12 960 filas:
2592 tiempos × cinco telescopios para el canal diferencial E2. Las columnas
`utc`, `flujo`, `incertidumbre`, `muestras_validas` y `avisos_*` tienen el
mismo significado descrito para el CSV de ETel4. `telescopio` identifica
ETel1–ETel5. Todos usan en estos archivos la energía efectiva 131,25 keV.
Los promedios se etiquetan en el centro del intervalo de cinco minutos.
El CSV conserva valores y contadores antes de la selección.

La máscara exploratoria de E2 acepta respectivamente 2323, 2269, 2238,
2305 y 2292 de 2592 muestras en ETel1–ETel5. Los cinco telescopios forman
un abanico de direcciones de observación del mismo instrumento. No son
cinco estaciones ni se deben promediar como si fueran mediciones repetidas
del mismo volumen. El orden norte-sur, la geometría y los límites nominales
del canal se describen en el Read-Me L2 de NOAA conservado en
`preparacion/documentacion/`.

### Segunda ionosonda: TO536, Kokubunji

Se descargó el producto manual de NICT
[`factor-manual-TO536-2024H.sjis.txt`](preparacion/comprobacion-octubre/factor-manual-TO536-2024H.sjis.txt),
del [archivo de parámetros escalados manualmente](https://wdc.nict.go.jp/Ionosphere/en/archive/isdj_manual_txt.html).
El registro `foF2` es la duodécima columna de parámetros del formato;
su valor numérico está en décimas de MHz, por lo que `121` se convierte
a 12,1 MHz. El formato y la convención horaria están descritos en el
[registro del conjunto de datos Kokubunji](https://isds-datadoi.nict.go.jp/wds/10.17594__567ced454d15b.html):
los escalados son manuales y horarios; los tiempos originales están en JST
(UTC+9). La conversión a UTC resta nueve horas, sin interpolar ni desplazar
los valores.

`datos/entorno/fof2_TO536.csv` contiene las 216 horas del intervalo UTC de
la práctica. Conserva el dato bruto y sus sufijos tal como aparecen;
212 registros no tienen sufijo y cuatro llevan `JR`. No se interpreta
el significado de esos sufijos ni se filtran automáticamente.
El conjunto no tiene la puntuación CS de GIRO: es un procedimiento de
escalado distinto, manual frente al automático de EB040.

TO536 está en 35,71° N, 139,49° E. El magnetómetro KAK está en
36,232° N, 140,186° E; la distancia geodésica entre ambos es **85,4 km**.
El par es útil para discutir observaciones ionosféricas y magnéticas
geográficamente próximas, pero no mide exactamente el mismo volumen.
EB040 y TO536 difieren casi nueve horas de longitud solar local; al poner
las dos series frente a UTC no se alinean sus horas locales ni se controla
por sí solo el ciclo diurno. La serie se utiliza para comparar, no como
sustitución de EB040 ni como calibración.

La ficha NICT solicita contactar con el centro antes de publicar o presentar
resultados para acordar reconocimiento y posible coautoría. Debe confirmarse
el reconocimiento requerido antes de incluir estos datos en material público.

### TEC global comparable en Ebro y Kokubunji

Se utilizan los nueve mapas diarios finales
[JPL IONEX de 2024](https://sideshow.jpl.nasa.gov/pub/iono_daily/IONEX_final/y2024/),
del 8 al 16 de octubre. Su cabecera describe mapas de TEC vertical derivados
de observaciones GPS, con malla de **2,5° en latitud y 5° en longitud**
y una época cada dos horas. El nodo **40° N, 0° E** se compara con el
nodo **35° N, 140° E**; son próximos a las ionosondas, no medidas
puntuales en ellas. Ambos pertenecen al mismo producto, distinto del
TEC Madrigal de 1° y cinco minutos usado en el gráfico anterior.

Los archivos `datos/entorno/tec_jpl_ebro.csv` y
`datos/entorno/tec_jpl_kokubunji.csv` contienen `utc` y `TEC_TECU`,
108 épocas por lugar entre el 8 a las 00:00 y el 16 a las 22:00 UTC.
Se extraen los nodos sin interpolación; el mapa de medianoche del día
siguiente se excluye para no duplicar épocas. El valor IONEX 9999
representa ausencia; la preparación falla si aparece en estos nodos.
No se presenta DTEC de Madrigal como incertidumbre del producto JPL.

`datos/entorno/procedencia_tec_jpl.json` registra URLs, nombres y SHA-256
de los nueve originales. `preparacion/scripts/preparar-tec-jpl.py` los
descarga únicamente si faltan y reproduce las dos series locales.
Como no hay referencia tranquila por localidad, las diferencias entre
curvas no prueban una respuesta causada por la tormenta.

### Figuras de contexto

![Esquema de coordenadas geográficas, celdas TEC y estaciones](preparacion/comprobacion-octubre/contexto-localizaciones.png)

![Abanico de direcciones de GOES-16 MPS-HI](preparacion/comprobacion-octubre/esquema-direcciones-GOES16.png)

![Series de las celdas TEC, cinco telescopios E2 y las dos ionosondas](preparacion/comprobacion-octubre/comparacion-regional-octubre.png)

El esquema global representa latitud y longitud, no incluye costas y sitúa
GOES-16 en su ranura geoestacionaria nominal de 2024. El esquema MPS-HI es
instrumental, no una proyección sobre el globo. Las gráficas temporales
muestran comparaciones de cobertura y forma; no establecen causalidad ni
equivalencia de instrumentos.

El detalle de conteos, correlaciones, máscaras, distancias, fuentes y huellas
de entrada se guarda en
`preparacion/comprobacion-octubre/resumen-comparacion-espacial.json`.
La revisión docente y las recomendaciones de alcance están en
`preparacion/ANALISIS_ESPACIAL_OCTUBRE.md`.
