# P3: análisis de datos del entorno terrestre

> **Copia de preparación local: no publicar todavía.** Antes de distribuir
> los datos, los notebooks o sus salidas, deben revisarse las condiciones
> de cada fuente y completarse los reconocimientos. NICT solicita contacto
> previo antes de publicar o presentar resultados con sus datos de Kokubunji.
> Esta copia no acredita los permisos de distribución.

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

Una vez aclarados los permisos, esta carpeta puede usarse como contenido
de un repositorio nuevo, independiente del repositorio original. Se
necesitará crear dicho repositorio y comprobar Binder con su dirección
real. Esta copia no se ha publicado ni se ha probado en Binder.
