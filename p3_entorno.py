import csv
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np


DATOS = Path(__file__).resolve().parent / "datos" / "entorno"


def leer_serie(nombre):
    with (DATOS / nombre).open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    if not filas:
        raise ValueError(f"Serie sin observaciones: {nombre}")
    serie = {"utc": np.array([fila["utc"] for fila in filas], dtype="datetime64[s]")}
    for campo in filas[0]:
        if campo != "utc":
            serie[campo] = np.array([float(fila[campo]) for fila in filas])
    if np.any(np.diff(serie["utc"]) <= np.timedelta64(0, "s")):
        raise ValueError(f"Fechas duplicadas o desordenadas: {nombre}")
    return serie


def leer_fof2_manual(nombre):
    with (DATOS / nombre).open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    if not filas:
        raise ValueError(f"Serie sin observaciones: {nombre}")
    utc = np.array([fila["utc"] for fila in filas], dtype="datetime64[s]")
    if np.any(np.diff(utc) <= np.timedelta64(0, "s")):
        raise ValueError(f"Fechas duplicadas o desordenadas: {nombre}")
    return {
        "utc": utc,
        "foF2_MHz": np.array([float(fila["foF2_MHz"]) for fila in filas]),
        "anotacion": np.array([fila["anotacion_raw_NICT"] for fila in filas]),
    }


def seleccionar_fof2(serie):
    confianza = serie["CS"]
    return (
        np.isfinite(serie["foF2_MHz"]) & (serie["foF2_MHz"] > 0)
        & (((confianza >= 80) & (confianza <= 100)) | (confianza == 999))
    )


def seleccionar_electrones(serie):
    return (
        np.isfinite(serie["flujo"]) & (serie["flujo"] > 0)
        & (serie["muestras_validas"] >= 270)
        & (serie["avisos_tiempo_muerto"] == 0)
        & (serie["avisos_fuera_banda"] == 0)
        & (serie["avisos_error_dinamico"] == 0)
    )


def dibujar_ionosfera(ejes, tec, fof2, seleccion):
    ejes[0].plot(tec["utc"], tec["TEC_TECU"], color="teal", label="TEC GNSS")
    ejes[0].fill_between(
        tec["utc"], tec["TEC_TECU"] - tec["DTEC_TECU"],
        tec["TEC_TECU"] + tec["DTEC_TECU"], color="teal", alpha=0.2,
        label="Error DTEC comunicado",
    )
    ejes[0].set_ylabel("TEC [TECU]")
    ejes[0].set_title("Madrigal · celda 41° N, 0° E")
    positivos = np.isfinite(fof2["foF2_MHz"]) & (fof2["foF2_MHz"] > 0)
    ejes[1].plot(fof2["utc"][positivos], fof2["foF2_MHz"][positivos],
                 ".", color="0.7", markersize=2, label="Todos los valores positivos")
    ejes[1].plot(fof2["utc"][seleccion], fof2["foF2_MHz"][seleccion],
                 ".", color="purple", markersize=2, label="Selección exploratoria CS")
    ejes[1].set_ylabel("foF2 [MHz]")
    ejes[1].set_title("GIRO · EB040, Ebro/Roquetes (40,8° N, 0,5° E)")
    for eje in ejes:
        eje.legend(loc="upper right", fontsize=8)


def dibujar_comparacion_ionosferas(ejes, tec_ebro, tec_japon, ebro, japon):
    ejes[0].plot(tec_ebro["utc"], tec_ebro["TEC_TECU"],
                 color="teal", label="Ebro · JPL 40° N, 0° E")
    ejes[0].plot(tec_japon["utc"], tec_japon["TEC_TECU"],
                 color="darkorange", label="Kokubunji · JPL 35° N, 140° E")
    ejes[0].set_ylabel("TEC [TECU]")
    ejes[0].set_title("TEC vertical · mapas JPL cada 2 horas")
    positivos = np.isfinite(ebro["foF2_MHz"]) & (ebro["foF2_MHz"] > 0)
    aceptados = seleccionar_fof2(ebro)
    ejes[1].plot(ebro["utc"][positivos], ebro["foF2_MHz"][positivos],
                 ".", color="0.75", markersize=2, label="Ebro · positivos antes del filtro")
    ejes[1].plot(ebro["utc"][aceptados], ebro["foF2_MHz"][aceptados],
                 ".", color="purple", markersize=2, label="Ebro · automático, CS seleccionado")
    validos = np.isfinite(japon["foF2_MHz"]) & (japon["foF2_MHz"] > 0)
    ejes[1].plot(japon["utc"][validos], japon["foF2_MHz"][validos],
                 ".", color="darkorange", markersize=3, label="Kokubunji · manual, horario")
    anotados = validos & (japon["anotacion"] != "")
    ejes[1].plot(japon["utc"][anotados], japon["foF2_MHz"][anotados],
                 "o", markerfacecolor="none", markeredgecolor="black",
                 markersize=6, label="Kokubunji · anotación original")
    ejes[1].set_ylabel("foF2 [MHz]")
    ejes[1].set_title("Ionosondas · escalado y cadencia diferentes")
    for eje in ejes:
        eje.legend(loc="upper right", fontsize=8)


def dibujar_electrones(eje, electrones, seleccion):
    positivos = np.isfinite(electrones["flujo"]) & (electrones["flujo"] > 0)
    eje.plot(electrones["utc"], np.where(positivos, electrones["flujo"], np.nan),
             color="0.7", linewidth=0.7, label="Positivos antes del filtro")
    eje.plot(electrones["utc"], np.where(seleccion, electrones["flujo"], np.nan),
             color="steelblue", linewidth=1, label="Selección exploratoria")
    sin_error = seleccion & ~np.isfinite(electrones["incertidumbre"])
    eje.plot(electrones["utc"][sin_error], electrones["flujo"][sin_error],
             "x", color="darkorange", label="Sin incertidumbre disponible")
    eje.set_yscale("log")
    eje.set_ylabel("Flujo diferencial\n[electrones / (cm² sr s keV)]")
    eje.set_title("GOES-16 · ETel4, E2 · energía efectiva 131,25 keV")
    eje.legend(loc="upper right", fontsize=8)


def formato_temporal(ejes, inicio="2024-10-08", fin="2024-10-17"):
    for eje in ejes:
        eje.set_xlim(np.datetime64(inicio), np.datetime64(fin))
        eje.grid(alpha=0.2)
    ejes[-1].xaxis.set_major_locator(mdates.DayLocator())
    ejes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%d"))
    ejes[-1].set_xlabel("Octubre de 2024, UTC")


def composicion():
    magnetico = leer_serie("magnetismo_horario.csv")
    tec = leer_serie("tec_41N_0E.csv")
    fof2 = leer_serie("fof2_EB040.csv")
    electrones = leer_serie("electrones_G16_ETel4_E2.csv")
    figura, ejes = plt.subplots(4, 1, figsize=(12, 10), sharex=True,
                                constrained_layout=True)
    ejes[0].plot(magnetico["utc"], magnetico["Dst_docente_nT"],
                 color="teal", label="Dst-docente")
    ejes[0].plot(magnetico["utc"], magnetico["Dst_provisional_nT"],
                 color="purple", label="Dst provisional de Kyoto")
    ejes[0].set_ylabel("nT")
    ejes[0].set_title("Medias horarias; huecos conservados")
    ejes[0].legend(loc="lower right", fontsize=8)
    dibujar_ionosfera(ejes[1:3], tec, fof2, seleccionar_fof2(fof2))
    dibujar_electrones(ejes[3], electrones, seleccionar_electrones(electrones))
    formato_temporal(ejes)
    return figura, ejes
