# P3: análisis de datos del entorno terrestre

> **Práctica en preparación.** Los resultados y filtros aún requieren
> revisión científica y los tiempos no se han probado con alumnado. Consulta
> la procedencia y las condiciones de uso en la documentación de los datos.

Prototipo docente sobre la tormenta geomagnética de octubre de 2024:

1. `01_del_magnetometro_al_Dst_docente.ipynb`: construcción de una
   aproximación docente y comparación con el Dst provisional de Kyoto.
2. `02_ionosfera_y_electrones.ipynb`: comparación de TEC y foF2 en Ebro
   y Kokubunji, y electrones de GOES-16.
3. `03_sintesis_entorno_terrestre.ipynb`: síntesis de las observaciones.

Los notebooks usan datos locales y no necesitan descargarlos durante la
práctica. Deben abrirse y ejecutarse desde la raíz de esta carpeta.
El diseño previsto es de 120 minutos, pero no se ha ensayado con alumnado.
Los resultados y filtros aún requieren revisión científica.

## Abrir en Binder

Elige uno de estos accesos para abrir el repositorio en un entorno Jupyter:

[![Abrir en mybinder.org](https://img.shields.io/badge/Abrir-mybinder.org-orange)](https://mybinder.org/v2/gh/ant-guerrero/P3-entorno-terrestre/main)
[![Abrir en 2i2c](https://img.shields.io/badge/Abrir-2i2c-blue)](https://2i2c.mybinder.org/v2/gh/ant-guerrero/P3-entorno-terrestre/main)
[![Abrir en GESIS](https://img.shields.io/badge/Abrir-GESIS-green)](https://gesis.mybinder.org/v2/gh/ant-guerrero/P3-entorno-terrestre/main)

mybinder.org distribuye las sesiones entre miembros de una federación;
los otros dos enlaces intentan acceder directamente a los servicios de
2i2c y GESIS. Comparten parte de la infraestructura y no se garantiza que
funcionen de forma independiente.

1. Pulsa un botón y espera a que se construya y abra el entorno. La primera
   vez puede tardar varios minutos.
2. Abre los notebooks en el orden indicado arriba y ejecuta sus celdas en
   orden, por ejemplo con **Run → Run All Cells** en JupyterLab.
3. La sesión es temporal: descarga tus archivos modificados antes de
   cerrarla. No introduzcas datos privados en estos servicios públicos.

Si un acceso falla, prueba otro o utiliza la ejecución local descrita
abajo. El 13 de diciembre de 2026 la página de 2i2c respondió desde
nuestra conexión, mientras que mybinder.org devolvió un error 403 y GESIS
no respondió. **No se ha comprobado el arranque de esta práctica en
ninguno de los tres servicios.**

## Ejecución local

En un entorno Python con Jupyter o VS Code, instalar las dependencias de
`requirements.txt`, seleccionar el kernel del entorno y ejecutar los
notebooks en orden. La versión utilizada para la comprobación local es
Python 3.12.10. Las dependencias no están fijadas a versiones concretas.

Con el entorno activado, puede repetirse la comprobación de los tres
cuadernos ejecutando:

```powershell
python preparacion\scripts\ejecutar-notebooks.py
```

Este comando actualiza las salidas de los notebooks de esta copia.
La comprobación bloquea las descargas mediante `urllib.request.urlopen`;
no es una prueba de aislamiento completo de la red.

## Datos y publicación

[DOCUMENTACION_DATOS.md](DOCUMENTACION_DATOS.md) conserva la procedencia,
limitaciones y condiciones conocidas del prototipo. Se han incluido
únicamente los archivos necesarios para los notebooks y algunas
referencias de procedencia: los materiales de preparación y auditoría
completos permanecen en la copia de trabajo original, por lo que algunas
rutas y comandos de ese documento no están incluidos aquí.

Esta práctica está en un repositorio distinto del repositorio original.
La ficha de NICT solicita contactar antes de enviar artículos o hacer
presentaciones científicas que utilicen sus datos; no especifica las
condiciones de redistribución para materiales docentes.
