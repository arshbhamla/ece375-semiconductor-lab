import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from sklearn.metrics import r2_score

raw_data_location_pt1 = r"C:\Users\Public\Projects\375-labs\Lab5_MOSFETs\lab5_pt1_output - Copy.csv"
raw_data_location_pt2 = r"C:\Users\Public\Projects\375-labs\Lab5_MOSFETs\lab5_pt2_output - Copy.csv"
spice_simulation_pt1 = r"C:\Users\Public\Projects\375-labs\Lab5_MOSFETs\lab5_mosfet_sim_spice_result_csv_file_pt1.csv"
spice_simulation_pt2 = r"C:\Users\Public\Projects\375-labs\Lab5_MOSFETs\lab5_mosfet_sim_spice_result_csv_file_pt2.csv"



def df_from_csv(file_location):
    return pd.read_csv(file_location)

def mosfet_subthreshold_model(Vgs, n, log_Is):
    k = 8.617e-5
    T = 300
    q = 1
    Vt = k*T / q
    Is = np.exp(log_Is)

    return Is * (np.exp((Vgs) / (n * Vt)) - 1)

def curve_fitting(voltage, current, model):
    return curve_fit(
            model,
            voltage,
            current,
            p0=[1.5, np.log(1e-18)], # n, log_Is
            bounds=(
                [1, np.log(1e-30)],
                [100, np.log(1e-5)]
            ),
            # sigma=current,
            # absolute_sigma=False,
            maxfev=2000000
        )

def flicker_noise(freq):
    return 5.9737 / freq

def main():
    data_pt1 = df_from_csv(raw_data_location_pt1)
    data_pt2 = df_from_csv(raw_data_location_pt2)
    print(data_pt1)
    print(data_pt2)

    # pt 1
    Vgs_pt1 = data_pt1["V_GS"] #in V
    Vds_pt1 = data_pt1["V_DS"] #in V
    Id_pt1 = data_pt1["I_D"]*1e3 # in mA

    plt.figure()
    plt.plot(Vds_pt1, Id_pt1)
    plt.xlabel("V_ds [V]")
    plt.ylabel("I_d [mA]")
    plt.title(f"Lab 5 MOSFET pt 1 IV Curve [Vgs = {Vgs_pt1[0]}]")


    # pt 2
    Vgs_pt2 = data_pt2["V_GS"] #in V
    Vds_pt2 = data_pt2["V_DS"] #in V
    Id_pt2 = data_pt2["I_D"]*1e3 # in A

    data_pt2_filtered = data_pt2[
        (data_pt2["V_GS"] >= 2.8) &
        (data_pt2["V_GS"] <= 3.5)
    ]
    Vgs_pt2_f = data_pt2_filtered["V_GS"] #in V
    Vds_pt2_f = data_pt2_filtered["V_DS"] #in V
    Id_pt2_f = data_pt2_filtered["I_D"] # in A

    plt.figure()
    plt.plot(Vgs_pt2_f, Id_pt2_f)
    plt.xlabel("V_ds [V]")
    plt.ylabel("I_d [A]")
    plt.axhline(y=1e-4, color='red', linestyle='--',
                label='Id = 0.1 mA')
    plt.yscale('log')
    plt.title(f"Lab 5 MOSFET Pt 2 IV Curve [Vds = {Vds_pt2_f.iloc[0]}]")

    # curve fitting for pt 2
    popt_pt2, pcov_pt2 = curve_fitting(Vgs_pt2, Id_pt2, mosfet_subthreshold_model)
    print(f"\nParameters: n = {round(popt_pt2[0], 3)}\nIs = {round(float(np.exp(popt_pt2[1]))*1e13,3)} * 10^-13 A\n")
    print(f"pconv = {pcov_pt2}")


    sim_data_pt1 = df_from_csv(spice_simulation_pt1)
    Vgs_pt1_sim = sim_data_pt1["Vgs"]
    Vds_pt1_sim = sim_data_pt1["Vds"]
    Id_pt1_sim = sim_data_pt1["Id"] * 1e3

    plt.figure()
    plt.plot(Vds_pt1, Id_pt1, '.', label='experimental data')
    plt.plot(Vds_pt1_sim, Id_pt1_sim, '-', label='spice sim')
    plt.xlabel("V_ds [V]")
    plt.ylabel("I_d [mA]")
    plt.title(f"Lab 5 MOSFET pt 1 experimental vs spice [Vgs = {Vgs_pt1[0]}]")
    plt.legend()

    sim_data_pt2 = df_from_csv(spice_simulation_pt2)
    Vgs_pt2_sim = sim_data_pt2["Vgs"]
    Vds_pt2_sim = sim_data_pt2["Vds"]
    Id_pt2_sim = sim_data_pt2["Id"] * 1e3

    plt.figure()
    plt.plot(Vgs_pt2, Id_pt2, '.', label='experimental data')
    plt.plot(Vgs_pt2_sim, Id_pt2_sim, '-', label='spice sim')
    plt.xlabel("V_gs [V]")
    plt.ylabel("I_d [mA]")
    plt.yscale("log")
    plt.title(f"Lab 5 MOSFET pt 2 experimental vs spice [Vds = {Vds_pt2.iloc[0]}]")
    plt.legend()

    # noise calculations
    
    noise_freq = np.linspace(10e3, 100e3+1, num=5000)
    noise_val = np.array([])
    for i in range(len(noise_freq)):
        freq = noise_freq[i]
        noise_calc = 1.1 + 0.69 + flicker_noise(freq)
        noise_val = np.append(noise_val, noise_calc)

    # print(noise_freq)
    # print(noise_val)

    plt.figure()
    plt.plot(noise_freq, noise_val)
    plt.xlabel("Frequency [Hz]")
    plt.ylabel("Current RMS [mA]")
    plt.title("Lab 5 MOSFET Current Plot")


main()
plt.show()
