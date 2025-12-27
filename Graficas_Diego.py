import matplotlib
import mne
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
"""En este script ploteo el promedio de los sujetos en diferentes condiciones experimentale y diferentes electrodos"""


#Uso el backend que me permita plotear la gráfica
matplotlib.use("Qt5Agg")

#Leo los epochs concatenados
epochs_F3 = mne.read_epochs("epochs_F3-epo.fif", preload=True)
epochs_Cz = mne.read_epochs("epochs_Cz-epo.fif", preload=True)
epochs_P4 = mne.read_epochs("epochs_P4-epo.fif", preload=True)

#Cambio sus unidades
epochs_F3.apply_function(lambda x: x / 1000)
epochs_Cz.apply_function(lambda x: x / 1000)
epochs_P4.apply_function(lambda x: x / 1000)

def moving_average(data, window_size):
    return np.convolve(data, np.ones(window_size) / window_size, mode='same')


#Creo las respuestas promediadas
evoked_F3_cong = epochs_F3["congruente"].average()
evoked_F3_inco = epochs_F3["incongruente"].average()

evoked_Cz_cong = epochs_Cz["congruente"].average()
evoked_Cz_inco = epochs_Cz["incongruente"].average()

evoked_P4_cong = epochs_P4["congruente"].average()
evoked_P4_inco = epochs_P4["incongruente"].average()

#Suavizo las gráficas
window_size = 150
# Aplica el suavizado a cada canal en los datos
evoked_F3_cong.data = np.apply_along_axis(moving_average, axis=1, arr=evoked_F3_cong.data, window_size=window_size)
evoked_F3_inco.data = np.apply_along_axis(moving_average, axis=1, arr=evoked_F3_inco.data, window_size=window_size)

evoked_Cz_cong.data = np.apply_along_axis(moving_average, axis=1, arr=evoked_Cz_cong.data, window_size=window_size)
evoked_Cz_inco.data = np.apply_along_axis(moving_average, axis=1, arr=evoked_Cz_inco.data, window_size=window_size)

evoked_P4_cong.data = np.apply_along_axis(moving_average, axis=1, arr=evoked_P4_cong.data, window_size=window_size)
evoked_P4_inco.data = np.apply_along_axis(moving_average, axis=1, arr=evoked_P4_inco.data, window_size=window_size)

# Gráfico para T_PALA y NT_PALA
figs_F3 = mne.viz.plot_compare_evokeds(
    [evoked_F3_cong, evoked_F3_inco],
    combine="mean",
    show=False  # No mostrar automáticamente
)

figs_Cz = mne.viz.plot_compare_evokeds(
    [evoked_Cz_cong, evoked_Cz_inco],
    combine="mean",
    show=False  # No mostrar automáticamente
)

figs_P4 = mne.viz.plot_compare_evokeds(
    [evoked_P4_cong, evoked_P4_inco],
    combine="mean",
    show=False  # No mostrar automáticamente
)

#Personalizo y guardo
for i, fig in enumerate(figs_F3):
    ax_main = fig.axes[0]  # Obtén el eje principal (el de las ondas)

    # Personaliza la leyenda y el título
    ax_main.legend(["Congruente", "Incongruente"], loc="upper left")
    ax_main.set_title("F3")

for i, fig in enumerate(figs_Cz):
    ax_main = fig.axes[0]  # Obtén el eje principal (el de las ondas)

    # Personaliza la leyenda y el título
    ax_main.legend(["Congruente", "Incongruente"], loc="upper left")
    ax_main.set_title("Cz")

for i, fig in enumerate(figs_P4):
    ax_main = fig.axes[0]  # Obtén el eje principal (el de las ondas)

    # Personaliza la leyenda y el título
    ax_main.legend(["Congruente", "Incongruente"], loc="upper left")
    ax_main.set_title("P4")

# Guardar las figuras de F3
for i, fig in enumerate(figs_F3):
    fig.savefig(f"evoked_F3_filtro_120_{i}.png", dpi=300, bbox_inches='tight')

# Guardar las figuras de Cz
for i, fig in enumerate(figs_Cz):
    fig.savefig(f"evoked_Cz_filtro_120_{i}.png", dpi=300, bbox_inches='tight')

# Guardar las figuras de P4
for i, fig in enumerate(figs_P4):
    fig.savefig(f"evoked_P4_filtro_120_{i}.png", dpi=300, bbox_inches='tight')