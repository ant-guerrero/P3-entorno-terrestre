# P3 · Análisis del entorno terrestre

Repositorio local de trabajo para la versión definitiva de la práctica.
Combina la reconstrucción docente del Dst del notebook 1 de `P3-revisada`
con los notebooks 2 y 3 de `P3-publicacion`.

## Secuencia de la práctica

1. `01_del_magnetometro_al_Dst_docente.ipynb`: construir un índice docente
   a partir de cuatro observatorios y compararlo con el Dst provisional de
   Kyoto. No reproduce el algoritmo oficial.
2. `02_ionosfera_y_electrones.ipynb`: explorar TEC, foF2 y flujo electrónico
   de GOES-16.
3. `03_sintesis_entorno_terrestre.ipynb`: reunir las observaciones y
   discutir sus diferencias y limitaciones.

Los notebooks usan datos locales y no descargan información al ejecutarse.
Abre esta carpeta como raíz del workspace en VS Code y ejecuta las celdas
en orden.

## Preparación

Se requiere Python 3.10 o posterior. En PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

En VS Code, selecciona el intérprete de `.venv` como kernel de los notebooks.

## Preguntas para Blackboard Ultra

Las preguntas de los tres notebooks están numeradas del 01 al 24. El archivo
`P3_preguntas_abiertas_QTI21.zip` contiene una copia como preguntas de
desarrollo para corrección manual. En Blackboard: **Gestionar bancos → + →
Importar desde paquete QTI 2.1**; después se pueden reutilizar en una prueba.
Las preguntas remiten a las gráficas de los notebooks, que no se incluyen en
el paquete. Comprueba los enunciados y la importación antes de usarlo con
alumnado.

Si se modifican los enunciados, ejecuta `python generar_banco_qti.py` para
regenerar el ZIP. El script comprueba que las 24 preguntas estén en orden.

## Contenido

- `datos/`: observaciones y series preparadas que usan los tres notebooks.
- `preparacion/comprobacion-octubre/`: referencia del Dst provisional de
  Kyoto utilizada en la comparación del notebook 1.
- `p3_magnetismo.py`, `p3_entorno.py` y `p3_contexto.py`: lectores y
  funciones auxiliares estrictamente necesarias para ejecutar los notebooks;
  no se incluyen los scripts de preparación ni las pruebas del repositorio
  de publicación.
- `DOCUMENTACION_DATOS.md`: procedencia, transformaciones y limitaciones.

Los resultados y filtros de ionosfera y electrones son exploratorios.
Consulta la documentación de datos antes de interpretar o redistribuirlos.
