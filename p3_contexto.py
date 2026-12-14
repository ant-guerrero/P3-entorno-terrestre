import csv
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
CONTEXT = ROOT / "datos" / "contexto"


def leer_actividad():
    archivo = CONTEXT / "ap_gfz_contexto.csv"
    with archivo.open(encoding="utf-8", newline="") as contenido:
        filas = list(csv.DictReader(contenido))
    if not filas:
        raise ValueError(f"Serie de actividad vacia: {archivo}")
    fechas = [fila["fecha_utc"] for fila in filas]
    if fechas != sorted(set(fechas)):
        raise ValueError("Las fechas de actividad deben ser unicas y crecientes")
    return filas


def seleccionar_dias(filas, corte, version, cantidad=5, mes=None):
    if version not in ("nowcast", "definitivo"):
        raise ValueError(f"Version de actividad desconocida: {version}")
    if cantidad < 1:
        raise ValueError("La cantidad de dias debe ser positiva")
    mes = mes if mes is not None else corte
    if (mes.year, mes.month) > (corte.year, corte.month):
        raise ValueError("El mes elegido es posterior al corte")
    candidatos = []
    for fila in filas:
        dia = datetime.fromisoformat(fila["fecha_utc"])
        if dia.year != mes.year or dia.month != mes.month:
            continue
        if dia + timedelta(days=1) > corte:
            continue
        medio = float(fila[f"ap_medio_{version}"])
        maximo = float(fila[f"ap_max_{version}"])
        if not np.isfinite(medio) or not np.isfinite(maximo):
            raise ValueError(f"Actividad incompleta para {dia.date()}")
        candidatos.append((medio, maximo, dia))
    candidatos.sort()
    if len(candidatos) < cantidad:
        raise ValueError(f"Solo hay {len(candidatos)} dias completos antes de {corte}")
    return candidatos[:cantidad]


def seleccionar_dias_manualmente(filas, dias, corte, version="nowcast"):
    if version not in ("nowcast", "definitivo"):
        raise ValueError(f"Version de actividad desconocida: {version}")
    if len(dias) != 5 or len(set(dias)) != 5:
        raise ValueError("Hay que elegir cinco dias distintos")
    por_fecha = {fila["fecha_utc"]: fila for fila in filas}
    seleccion = []
    for texto in dias:
        dia = datetime.fromisoformat(texto)
        if dia.time() != datetime.min.time() or dia + timedelta(days=1) > corte:
            raise ValueError(f"El dia {texto} no habia terminado al llegar el corte")
        if texto not in por_fecha:
            raise ValueError(f"No hay datos de actividad para {texto}")
        fila = por_fecha[texto]
        medio = float(fila[f"ap_medio_{version}"])
        maximo = float(fila[f"ap_max_{version}"])
        if not np.isfinite(medio) or not np.isfinite(maximo):
            raise ValueError(f"Actividad incompleta para {texto}")
        seleccion.append((medio, maximo, dia))
    return seleccion


def perfil_diurno(utc, valores, seleccion, corte=None):
    utc = np.asarray(utc, dtype="datetime64[s]")
    valores = np.asarray(valores, dtype=float)
    if utc.ndim != 1 or valores.shape != utc.shape:
        raise ValueError("Las fechas y los valores deben ser vectores del mismo tamaño")
    if len(seleccion) != 5:
        raise ValueError("La referencia requiere cinco dias")
    dias = [np.datetime64(dia.date(), "D") for _, _, dia in seleccion]
    if len(set(dias)) != 5:
        raise ValueError("Hay dias duplicados en la referencia")
    if corte is not None and any(dia + np.timedelta64(1, "D") > np.datetime64(corte) for dia in dias):
        raise ValueError("La referencia incluye un dia aun no terminado")
    fecha = utc.astype("datetime64[D]")
    hora = (utc.astype("datetime64[h]").astype(int) % 24).astype(int)
    diario = np.full((len(dias), 24), np.nan)
    for i, dia in enumerate(dias):
        for h in range(24):
            validos = (fecha == dia) & (hora == h) & np.isfinite(valores)
            if validos.any():
                diario[i, h] = np.median(valores[validos])
    perfil = np.full(24, np.nan)
    cantidad = np.isfinite(diario).sum(axis=0)
    for h in np.flatnonzero(cantidad >= 4):
        perfil[h] = np.median(diario[np.isfinite(diario[:, h]), h])
    return perfil, cantidad
