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

def curve_fitting_pt2(voltage, current, model):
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

Cox_1 = 3.1e-7

def flicker_noise(freq):
    return 16.974 / np.sqrt(freq)

def mosfet_triode_calc(Vg, Vd, Vt):
    return 100*100*Cox_1*((Vg - Vt)*Vd)*1e3

def mosfet_subsaturation_calc(Vg, Vd, Vt):
    return 100*100*Cox_1*((Vg - Vt)*Vd - 0.5*Vd**2)*1e3

def mosfet_saturation_calc(Vg, Vd, Vt):
    return 0.5*100*100*Cox_1*((Vg - Vt)**2)*1e3

def mobility_triode(Vd, mu, Cox, Vt):
    return mu*100*Cox*((3.5 - Vt)*Vd)*1e3

def curve_fitting_pt1(model, voltage, current):

    return curve_fit(
        model,
        voltage,
        current,
        p0=[100, 1e-7, 2.5],
        bounds=(
            [50, 1e-12, 1],
            [500, 1e-3, 8]
        ),
        maxfev=2000000
    )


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
    popt_pt2, pcov_pt2 = curve_fitting_pt2(Vgs_pt2, Id_pt2, mosfet_subthreshold_model)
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

    # calculated values
    vds_range = np.linspace(0, 2.5, num=1000)
    vgs_calc = 3.5
    Vt_calc = 1.5

    triode_calc = np.array([])
    subsat_calc = np.array([])
    saturation_calc = np.array([])
    for i in range(len(vds_range)):
        vds_calc = vds_range[i]
        triode_calc = np.append(triode_calc, mosfet_triode_calc(vgs_calc, vds_calc, Vt_calc))
        subsat_calc = np.append(subsat_calc, mosfet_subsaturation_calc(vgs_calc, vds_calc, Vt_calc))
        saturation_calc = np.append(saturation_calc, mosfet_saturation_calc(vgs_calc, vds_calc, Vt_calc))

    plt.figure()
    plt.plot(vds_range, triode_calc, label='Triode')
    plt.plot(vds_range, subsat_calc, label='Sub-saturation')
    plt.plot(vds_range, saturation_calc, label='Saturation')
    plt.xlabel("Vds [V]")
    plt.ylabel("Current RMS [mA]")
    plt.title("Lab 5 MOSFET Current Plot")
    plt.legend()


    # 0 to 0.2 triode
    # 0.2 to 0.4 sub-saturation
    # 0.4 to 2.5 saturation

    # filtered and combined result
    triode_filter = (vds_range >= 0) & (vds_range < 0.4)
    subsat_filter = (vds_range >= 0.4) & (vds_range < 2)
    saturation_filter = (vds_range >= 2) & (vds_range <= 2.5)

    plt.figure()
    plt.plot(vds_range[triode_filter], triode_calc[triode_filter], label='Triode')
    plt.plot(vds_range[subsat_filter], subsat_calc[subsat_filter], label='Sub-saturation')
    plt.plot(vds_range[saturation_filter], saturation_calc[saturation_filter], label='Saturation')
    plt.xlabel("Vds [V]")
    plt.ylabel("Current RMS [mA]")
    plt.title("Lab 5 MOSFET Current Plot")
    plt.legend()


    # all plots

    plt.figure()
    plt.plot(vds_range[triode_filter], triode_calc[triode_filter], label='Calculated Data (Triode)')
    plt.plot(vds_range[subsat_filter], subsat_calc[subsat_filter], label='Calculated Data (Pinchoff Beginning)')
    plt.plot(vds_range[saturation_filter], saturation_calc[saturation_filter], label='Calculated Data (Saturation)')
    plt.plot(Vds_pt1, Id_pt1, '.', label='Experimental Data')
    plt.plot(Vds_pt1_sim, Id_pt1_sim, '-', label='Simulated Data Data')
    plt.xlabel("Vds [V]")
    plt.ylabel("Current [mA]")
    plt.title("Lab 5 MOSFET IV Curve All Plots")
    plt.legend()


    # curve fitting mobility
    data_pt1_filtered = data_pt2[
        (data_pt1["V_DS"] >= 0) &
        (data_pt1["V_DS"] <= 0.5)
    ]
    Vds_pt1_filtered = data_pt1_filtered["V_DS"] #in V
    Id_pt1_filtered = data_pt1_filtered["I_D"]*1e3 # in mA

    popt_pt1, pcov_pt1 = curve_fitting_pt1(mobility_triode, Vds_pt1_filtered, Id_pt1_filtered)
    print(f"\nMobility = {round(popt_pt1[0],3)} cm^2/(V*s)\nCox' = {round(popt_pt1[1]*1e9,3)}nC\nVt = {round(popt_pt1[2],3)}V\n")



main()
# plt.show()
