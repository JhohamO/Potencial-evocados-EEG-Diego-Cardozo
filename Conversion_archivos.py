import pandas as pd
import numpy as np
import mne
import pybv
import glob
import scipy.io
import re
import json

"""En este script, convertí los archivos mat a BrainVision. Además, creo el diccionario de marcadores que posteriormente
voy a usar"""

#Leo los archivos mat
# archivos_mat = glob.glob("Archivos mat\\*.mat")


#Quito el sujeto que me generó problema
# archivos_mat.remove('Archivos mat\\F30.mat')
# archivos_mat.remove('Archivos mat\\F32.mat')
# archivos_mat.remove('Archivos mat\\M03.mat')
# archivos_mat.remove('Archivos mat\\M05.mat')

archivos_mat = ['Archivos mat\\F30.mat', 'Archivos mat\\F32.mat', 'Archivos mat\\M03.mat', 'Archivos mat\\M05.mat']

#Leo los archivos de Superlab
archivos_txt = glob.glob("Datos\\*.txt")

#Creo el diccionario de los marcadores
tipos = ["congruente", "incongruente"]
opciones = ["positiva", "negativa", "estudiante", "reincorporado"]

# Crear el diccionario con una numeración secuencial
diccionario = {f"{tipo}/{opcion}": i+1 for i, (tipo, opcion) in enumerate([(t, o) for t in tipos for o in opciones])}

with open("diccionario_marcadores.json", "w", encoding="utf-8") as archivo:
    json.dump(diccionario, archivo, ensure_ascii=False, indent=4)

del tipos, opciones

#Lista de categorias de las palabras
pal_positivas = ['Salud', 'Amistad', 'Familia', 'Alegría', 'Dialogo', 'Libertad', 'Éxito', 'Orden', 'Verdad', 'Ayudar']
pal_negativas = ['Muerte', 'Agresión', 'Guerra', 'Asesino', 'Peligro', 'Miedo', 'Pobreza', 'Matar', 'Mentiras', 'Crimen']
pal_estudiantes = ['Estudiante', 'Aprendiz', 'Joven', 'Alumno']
pal_reincorporados = ['Exguerrillero', 'Ex FARC', 'Excombatiente', 'Reinsertado']

for nombredoc in archivos_mat:
    #Leo uno de los archivos de Labchart
    # nombredoc = archivos_mat[0]
    archivo_mat = scipy.io.loadmat(nombredoc)

    #Archivo txt correspondiente
    archivo_txt = pd.read_csv(f"Datos\\{nombredoc[-7:-4]}.txt", delimiter="\t", skiprows=5)

    #Dejo en el mat solo los marcadores de interés
    marcadores = archivo_mat["com"]
    marcadores = marcadores[(marcadores[:, 4] == 4) | (marcadores[:, 4] == 6)]

    #Dejo solo la info de interés en el text
    eventos_interes = ["Marcador_bloque34", "Marcador_bloque6"]
    eventos = archivo_txt[archivo_txt['Name.3'].isin(eventos_interes)].index + 1
    texto_evento = archivo_txt.loc[eventos, "Name.3"].values
    nombres_eventos = [re.sub(r'.*\((?:[^,]+),\s*([^)]+)\)', r'\1', texto) for texto in texto_evento]

    del eventos_interes, eventos, texto_evento

    secuencia_marcadores = []

    #Recorro los nombres de los eventos para hacer la secuencia de marcadores
    for i_event, na_event in enumerate(nombres_eventos):
        if i_event < 40 and na_event in pal_positivas:
            texto = "congruente/positiva"
        elif i_event < 40 and na_event in pal_negativas:
            texto = "congruente/negativa"
        elif i_event < 40 and na_event in pal_estudiantes:
            texto = "congruente/estudiante"
        elif i_event < 40 and na_event in pal_reincorporados:
            texto = "congruente/reincorporado"
        elif i_event >= 40 and na_event in pal_positivas:
            texto = "incongruente/positiva"
        elif i_event >= 40 and na_event in pal_negativas:
            texto = "incongruente/negativa"
        elif i_event >= 40 and na_event in pal_estudiantes:
            texto = "incongruente/estudiante"
        else:
            texto = "incongruente/reincorporado"

        secuencia_marcadores.append(diccionario[texto])

    """Paso el archivo a fif"""
    # Extraigo los datos, e inicios y finales de los canales
    datosMat = archivo_mat["data"][0]
    inicios = archivo_mat["datastart"]
    finales = archivo_mat["dataend"]

    # Voy a llenar la info de los canales de EEG
    datosEEG = []

    for canal in range(len(archivo_mat["titles"])):
        inicio = inicios[canal][1]
        final = finales[canal][1]
        datosEEG.append(datosMat[int(inicio):int(final)])

    # Convierto la matriz a un array
    datosEEG = np.array(datosEEG) * 1000

    # Creo la matriz de eventos que usaré al convertir el archivo
    eventos = np.zeros([len(secuencia_marcadores), 2])

    # La lleno con los tiempos y el identificador de cada marcador
    eventos[:, 0] = marcadores[:, 2]
    eventos[:, 1] = secuencia_marcadores

    # Paso a enteros la matriz
    eventos = eventos.astype(int)

    """Código para mover Fz en la misma posición"""
    # Identifico la posición de Fz
    titulos = archivo_mat["titles"]
    pos_Fz = np.where(titulos == 'FZ ')[0][0]  # Encuentra la posición actual de Fz

    # Si Fz no está en la posición 2 (índice 1 en Python), lo movemos y desplazamos los demás
    if pos_Fz != 1:
        # Mover Fz a la posición 2 y desplazar los demás
        titulos = np.insert(np.delete(titulos, pos_Fz), 1, titulos[pos_Fz])
        datosEEG = np.insert(np.delete(datosEEG, pos_Fz, axis=0), 1, datosEEG[pos_Fz], axis=0)

    # Guardo el archivo
    pybv.write_brainvision(data=datosEEG, sfreq=1000,
                           ch_names=titulos, fname_base=nombredoc[-7:-4], folder_out="./ArchivosBrainVision",
                           events=eventos, overwrite=True)