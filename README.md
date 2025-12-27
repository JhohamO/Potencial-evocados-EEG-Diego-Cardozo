# Extracción de potenciales evocados (ERP) a partir de datos EEG con MNE-Python

## Descripción general del repositorio

Este repositorio contiene una **línea de procesamiento y análisis de señales EEG**, que abarca desde la conversión de archivos crudos hasta la visualización de promedios grupales de potenciales evocados bajo distintas condiciones experimentales.

El flujo de trabajo está diseñado para datos adquiridos con **LabChart / SuperLab**, posteriormente convertidos a **formato BrainVision**, y procesados utilizando **MNE-Python**.

La pipeline incluye:

- Conversión de archivos crudos
- Segmentación temporal en epochs
- Extracción de medidas de potenciales evocados (N200, P300)
- Consolidación de resultados para análisis estadístico
- Visualización de promedios grupales por condición experimental

Los datos utilizados pertenecen al estudiante de la tesis de la Maestría en Neurociencia Social Diego Cardozo.

---

## Estructura general del pipeline

1. Conversión de archivos crudos y construcción de marcadores experimentales  
2. Segmentación de datos EEG en epochs  
3. Cuantificación de potenciales evocados  
4. Visualización de promedios grupales  

---

## Descripción de los scripts

### 1. `Conversion_archivos.py`

Este script constituye el **punto de entrada.**. Se encarga de la conversión de archivos EEG desde formato `.mat` a **BrainVision**, y de la construcción del diccionario de marcadores experimentales.

#### Funcionalidades principales

- Lectura de archivos `.mat` generados en LabChart
- Lectura de archivos `.txt` de SuperLab con información de eventos
- Construcción de un diccionario de marcadores que codifica:
  - Congruencia × tipo de estímulo
- Asignación de códigos numéricos a cada evento experimental
- Extracción y reorganización de canales EEG
  - Asegura una disposición consistente (por ejemplo, fijando la posición de **Fz**)
- Conversión de las señales a microvoltios
- Exportación de los datos en formato BrainVision:
  - `.vhdr`
  - `.vmrk`
  - `.eeg`
- Guardado del diccionario de marcadores en formato `.json` para uso posterior

#### Librerías utilizadas

- `pandas` — lectura y manipulación de archivos de texto
- `numpy` — operaciones numéricas
- `scipy` — carga de archivos `.mat`
- `mne` — manejo de estructuras EEG
- `pybv` — escritura de archivos BrainVision
- `glob` — manejo de múltiples archivos
- `re` — procesamiento de texto
- `json` — guardado del diccionario de marcadores

---

### 2. `Creacion_epochs.py`

Este script realiza la **segmentación temporal (epoching)** de los datos EEG a partir de los archivos BrainVision generados previamente.

#### Procedimiento

- Lectura de archivos BrainVision (`.vhdr`)
- Aplicación de filtro pasabanda:
  - 0.1 – 25 Hz
- Extracción de eventos desde las anotaciones
- Asignación de eventos usando el diccionario de marcadores (`.json`)
- Creación de epochs con:
  - Ventana temporal definida
  - Corrección de línea base
- Guardado de los epochs en formato `.fif`

Este paso prepara los datos para procesos posteriores de limpieza, cuantificación y análisis.

#### Librerías utilizadas

- `mne` — lectura, filtrado y creación de epochs
- `pandas` — soporte general de datos
- `numpy` — operaciones numéricas
- `glob` — lectura de múltiples archivos
- `json` — carga del diccionario de marcadores
- `matplotlib` — backend gráfico requerido por MNE

---

### 3. `Promedios_limpios.py`

Este script se encarga de la **cuantificación de potenciales evocados** (N200 y P300) a partir de epochs previamente limpiados, y de la consolidación de resultados para análisis estadístico.

#### Funcionalidades principales

- Lectura de archivos de epochs limpios (`.fif`)
- Identificación y exclusión de canales marcados como malos
- Cálculo de promedios de amplitud en ventanas temporales específicas:
  - **N200:** 200–350 ms
  - **P300:** 300–500 ms
- Cálculo de promedios para distintas combinaciones de condiciones experimentales
- Organización de resultados por:
  - Sujeto
  - Canal
  - Condición experimental
- Exportación de resultados a un archivo **Excel** con múltiples hojas
- Concatenación de epochs por canales de interés:
  - F3
  - Cz
  - P4
- Guardado de epochs concatenados para análisis grupales posteriores

Este script conecta el procesamiento EEG con análisis estadísticos en entornos externos.

#### Librerías utilizadas

- `mne` — manipulación y promediado de epochs
- `pandas` — creación y exportación de archivos Excel
- `numpy` — cálculos numéricos
- `glob` — manejo de archivos

---

### 4. `Graficas_Diego.py`

Este script corresponde a la **etapa final de visualización** del pipeline, generando gráficos de potenciales evocados promedio a nivel grupal.

#### Funcionalidades principales

- Lectura de epochs concatenados por canal
- Conversión de unidades a microvoltios
- Cálculo de promedios por condición:
  - Congruente
  - Incongruente
- Suavizado de señales mediante promedio móvil
- Visualización comparativa de ondas ERP utilizando funciones nativas de MNE
- Personalización de títulos, leyendas y estilos
- Guardado de figuras en alta resolución

#### Librerías utilizadas

- `mne` — visualización y manejo de potenciales evocados
- `numpy` — suavizado y procesamiento numérico
- `matplotlib` — generación y guardado de figuras
- `pandas` — soporte general de datos

---

## Notas finales

- Ningun dato se versiona en GitHub.
- El repositorio contiene únicamente código y estructura reproducible.
- El código de limpieza de artefactos no está incluido en este repositorio.

---



