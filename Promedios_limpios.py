import mne
import pandas as pd
import numpy as np
import glob

"""Cuantifico los potenciales evocados en todos los canales de interés y guardo la infor para analizar en 
un BD de excel """

#Leo la ruta de los archivos limpios
epochs_limpios = glob.glob("Limpios\\*.fif")

#Creo la lista de epochs
listas_epochs = {
    "F3": [],
    "CZ": [],
    "P4": []
}
dic_malos = {}

"""Creo la lista de nombres para las columnas"""
# Nombres originales
channels = ['F3 ', 'FZ ', 'F4 ', 'CZ ', 'CPZ', 'P3 ', 'PZ ', 'P4 ']

#Creo la lista de canales que voy a plotear
canales_plotear = [channels[0], channels[3], channels[-1]]

# Limpiar espacios y definir sufijos
channels = [ch.strip() for ch in channels]
sufijos = ['con', 'inc', 'pe', 'nex', 'pex', 'ne']

# Crear combinaciones
canales_con_sufijos = [f"{ch}_{suf}" for suf in sufijos for ch in channels]

#---Creo el diccionario donde voy a guardar los datos
datos_excel = {
    "N200": np.zeros([len(epochs_limpios), len(canales_con_sufijos)]),
    "P300": np.zeros([len(epochs_limpios), len(canales_con_sufijos)])
}

sujetos = []
"""Voy a hacer el recorrido"""

for n_sujeto, nombredoc in enumerate(epochs_limpios):
# nombredoc = epochs_limpios[0]
    #Leo un archivo
    epoch = mne.read_epochs(nombredoc, preload=True)
    sujetos.append(nombredoc[-11:-8])

    #Extraigo los canales malos para después quitarlos
    bad_channels = epoch.info['bads']
    ch_names = epoch.ch_names
    """Tendré que concatenar por canales individuales"""
    #Voy a agregar a las listas de epochs si no tienen los canales malo
    for ch in canales_plotear:
        if ch not in bad_channels:
            datos_canal = epoch.copy().pick_channels([ch])
            listas_epochs[ch.strip()].append(datos_canal)

    #Creo los promedios de 200-350 (N200) para todas las condiciones
    amplitud_prom_N200_congruentes = epoch["congruente"].crop(tmin=0.2, tmax=0.35).average().data.mean(axis=1)
    amplitud_prom_N200_incongruentes = epoch["incongruente"].crop(tmin=0.2, tmax=0.35).average().data.mean(axis=1)

    #Ahora el 300-500
    amplitud_prom_P300_congruentes = epoch["congruente"].crop(tmin=0.3, tmax=0.5).average().data.mean(axis=1)
    amplitud_prom_P300_incongruentes = epoch["incongruente"].crop(tmin=0.3, tmax=0.5).average().data.mean(axis=1)

    """Para el otro tipo de evento tengo que combinar eventos"""
    epoch_con_pose = epoch[['congruente/positiva', 'congruente/estudiante']]
    epoch_con_negr = epoch[["congruente/negativa", "congruente/reincorporado"]]
    epoch_inc_posr = epoch[["incongruente/positiva", "incongruente/reincorporado"]]
    epoch_inc_nege = epoch[["incongruente/negativa", "incongruente/estudiante"]]
    #
    #Ahora hago el promedio
    amplitud_prom_N200_con_pose = epoch_con_pose.copy().crop(tmin=0.2, tmax=0.35).average().data.mean(axis=1)
    amplitud_prom_N200_con_negr = epoch_con_negr.copy().crop(tmin=0.2, tmax=0.35).average().data.mean(axis=1)
    amplitud_prom_N200_inc_posr = epoch_inc_posr.copy().crop(tmin=0.2, tmax=0.35).average().data.mean(axis=1)
    amplitud_prom_N200_inc_nege = epoch_inc_posr.copy().crop(tmin=0.2, tmax=0.35).average().data.mean(axis=1)

    amplitud_prom_P300_con_pose = epoch_con_pose.crop(tmin=0.3, tmax=0.5).average().data.mean(axis=1)
    amplitud_prom_P300_con_negr = epoch_con_negr.crop(tmin=0.3, tmax=0.5).average().data.mean(axis=1)
    amplitud_prom_P300_inc_posr = epoch_inc_posr.crop(tmin=0.3, tmax=0.5).average().data.mean(axis=1)
    amplitud_prom_P300_inc_nege = epoch_inc_nege.crop(tmin=0.3, tmax=0.5).average().data.mean(axis=1)

    #Voy a reemplazar los valores de los canales malos por vacíos
    for bad in bad_channels:
        idx = ch_names.index(bad)

        amplitud_prom_N200_congruentes[idx] = np.nan
        amplitud_prom_N200_incongruentes[idx] = np.nan

        amplitud_prom_P300_congruentes[idx] = np.nan
        amplitud_prom_P300_incongruentes[idx] = np.nan

        amplitud_prom_N200_con_pose[idx] = np.nan
        amplitud_prom_N200_con_negr[idx] = np.nan
        amplitud_prom_N200_inc_posr[idx] = np.nan
        amplitud_prom_N200_inc_nege[idx] = np.nan

        amplitud_prom_P300_con_pose[idx] = np.nan
        amplitud_prom_P300_con_negr[idx] = np.nan
        amplitud_prom_P300_inc_posr[idx] = np.nan
        amplitud_prom_P300_inc_nege[idx] = np.nan


    #Concanteno en las columnas
    amplitudes_N200 = np.concatenate((amplitud_prom_N200_congruentes, amplitud_prom_N200_incongruentes,
                                      amplitud_prom_N200_con_pose, amplitud_prom_N200_con_negr, amplitud_prom_N200_inc_posr,
                                      amplitud_prom_N200_inc_nege))

    amplitudes_P300 = np.concatenate((amplitud_prom_P300_congruentes, amplitud_prom_P300_incongruentes,
                                      amplitud_prom_P300_con_pose, amplitud_prom_P300_con_negr, amplitud_prom_P300_inc_posr,
                                      amplitud_prom_P300_inc_nege))

    datos_excel["N200"][n_sujeto, :] = amplitudes_N200
    datos_excel["P300"][n_sujeto, :] = amplitudes_P300


"""Tendré que concatenar por canales individuales"""
##
#Ahora guardo el excel
dfs_dict = {
    nombre_hoja: pd.DataFrame(matriz, index=sujetos, columns=canales_con_sufijos)
    for nombre_hoja, matriz in datos_excel.items()
}

with pd.ExcelWriter('Promedios_Diego_Cardozo.xlsx') as writer:
    for hoja, df in dfs_dict.items():
        df.to_excel(writer, sheet_name=hoja)

##
#Voy a concatenar los canales y guardar esa info
epochs_F3 = mne.concatenate_epochs(listas_epochs["F3"])
epochs_CZ = mne.concatenate_epochs(listas_epochs["CZ"])
epochs_P4 = mne.concatenate_epochs(listas_epochs["P4"])

#Guardo los epochs concatenados
epochs_F3.save("epochs_F3-epo.fif", overwrite=True)
epochs_CZ.save("epochs_Cz-epo.fif", overwrite=True)
epochs_P4.save("epochs_P4-epo.fif", overwrite=True)