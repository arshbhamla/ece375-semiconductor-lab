
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from sklearn.metrics import r2_score

raw_data_location_pt1 = r"C:\Users\Public\Projects\375-labs\Lab5_MOSFETs\lab5_pt1_output - Copy.csv"
raw_data_location_pt2 = r"C:\Users\Public\Projects\375-labs\Lab5_MOSFETs\lab5_pt2_output - Copy.csv"


def df_from_csv(file_location):
    return pd.read_csv(file_location)

def mosfet_subthreshold_model(Vgs, n, log_Is, Vth):
    k = 8.617e-5
    T = 300
    q = 1
    Vt = k*T / q
    Is = np.exp(log_Is)

    return Is * (np.exp((Vgs - Vth) / (n * Vt)) - 1)

def curve_fitting(voltage, current, model):
    return curve_fit(
            model,
            voltage,
            current,
            p0=[1.5, np.log(1e-18), 2.5], # n, log_Is, Vth
            bounds=(
                [1, np.log(1e-30), 0],
                [100, np.log(1e-5), 5]
            ),
            # sigma=current,
            # absolute_sigma=False,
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
    data_pt2_filtered = data_pt2[
        (data_pt2["V_GS"] >= 2.8) &
        (data_pt2["V_GS"] <= 3.5)
    ]
    Vgs_pt2 = data_pt2_filtered["V_GS"] #in V
    Vds_pt2 = data_pt2_filtered["V_DS"] #in V
    Id_pt2 = data_pt2_filtered["I_D"] # in A

    plt.figure()
    plt.plot(Vgs_pt2, Id_pt2)
    plt.xlabel("V_ds [V]")
    plt.ylabel("I_d [A]")
    plt.yscale('log')
    plt.title(f"Lab 5 MOSFET Pt 2 IV Curve [Vds = {Vds_pt2.iloc[0]}]")


    # curve fitting for pt 2
    popt_pt2, pcov_pt2 = curve_fitting(Vgs_pt2, Id_pt2, mosfet_subthreshold_model)
    print(f"\nParameters: n = {popt_pt2[0]}, Is = {np.exp(popt_pt2[1])}A, Vth = {popt_pt2[2]}V")


main()
# plt.show()
