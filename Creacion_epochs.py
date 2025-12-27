import mne
import pandas as pd
import numpy as np
import glob
import json
import matplotlib

matplotlib.use("Qt5Agg")

"""En este script, se leen los archivos BrainVision, y se crean los epochs a partir de estos"""

#Leo la ruta de los archivos
archivos_vhdr = glob.glob("ArchivosBrainVision\\*.vhdr")

#Leo el diccionario de marcadores
with open("diccionario_marcadores.json", "r", encoding="utf-8") as archivo:
    diccionario_marcadores = json.load(archivo)

for nombredoc in archivos_vhdr:
    #Selecciono el archivo para programar
    # nombredoc = archivos_vhdr[0]

    #Leo el archivo como un eeg
    raw = mne.io.read_raw_brainvision(nombredoc, preload=True)

    #Lo filtro
    raw_filtered = raw.filter(0.1, 25)

    # #Extraigo las anotaciones
    # annotations = raw_filtered.annotations

    #Saco los eventos desde las anotaciones
    events, event_id = mne.events_from_annotations(raw_filtered)

    #Cambio el event id por el diccionario
    event_id = diccionario_marcadores

    #Defino las características de los epochs
    tmin = -0.1
    tmax = 0.5
    baseline = (None, 0)

    #Creo los epochs
    epochs = mne.Epochs(
        raw_filtered,
        tmin=tmin,
        tmax=tmax,
        baseline=baseline,
        events=events,
        event_id=event_id
    )

    epochs.save(f"Epochs\\{nombredoc[-8:-5]}-epo.fif", overwrite=True)