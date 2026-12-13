import ast
import sys
from pathlib import Path

import nbformat
from jupyter_client import KernelManager
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[2]
NOMBRES = (
    "01_del_magnetometro_al_Dst_docente.ipynb",
    "02_ionosfera_y_electrones.ipynb",
    "03_sintesis_entorno_terrestre.ipynb",
)


def main():
    for nombre in NOMBRES:
        ruta = ROOT / nombre
        notebook = nbformat.read(ruta, as_version=4)
        celdas_codigo = [celda for celda in notebook.cells if celda.cell_type == "code"]
        for celda in celdas_codigo:
            ast.parse(celda.source)
        notebook.cells.insert(0, nbformat.v4.new_code_cell(
            "import urllib.request\n"
            "def sin_red(*args, **kwargs):\n"
            "    raise RuntimeError('Descarga inesperada durante la ejecución local')\n"
            "urllib.request.urlopen = sin_red"
        ))
        gestor = KernelManager(kernel_name="python3")
        gestor.kernel_spec.argv[0] = sys.executable
        cliente = NotebookClient(
            notebook, km=gestor, timeout=180,
            resources={"metadata": {"path": str(ROOT)}},
        )
        try:
            cliente.execute()
        finally:
            if gestor.has_kernel:
                gestor.shutdown_kernel(now=True)
        notebook.cells.pop(0)
        for numero, celda in enumerate(notebook.cells, start=1):
            if celda.cell_type == "code":
                celda.execution_count -= 1
                assert celda.execution_count is not None
                assert not any(salida.output_type == "error" for salida in celda.outputs), numero
        nbformat.validate(notebook)
        nbformat.write(notebook, ruta)
        figuras = sum(
            "image/png" in salida.get("data", {})
            for celda in celdas_codigo for salida in celda.outputs
        )
        print(f"OK: {nombre}; {len(celdas_codigo)} celdas; {figuras} figuras", flush=True)


if __name__ == "__main__":
    main()
