
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.special import lambertw
from sklearn.metrics import r2_score

raw_data_location = r"C:\Users\Public\Projects\375-labs\Lab4_BJTs\ECE375_lab4_raw_data.csv"
spice_data_location = r"C:\Users\Public\Projects\375-labs\Lab4_BJTs\lab4_bjt_spice_sim_results_csvFile.csv"


def df_from_csv(file_location):
    return pd.read_csv(file_location)

def calc_gain(Ib, Ic):
    return Ic / Ib

def bjt_Ic_model(Vce, n, ln_Is, ln_beta_R, Va):
    k = 8.617e-5 # eV / K
    T = 300 # K
    q = 1 # e
    Vt = k*T / q
    Vbe = 0.8

    Is = np.exp(ln_Is)
    beta_R = np.exp(ln_beta_R)

    Vbc = Vbe - Vce

    Ic = (Is * np.expm1(Vbe / (n * Vt)) - (Is / beta_R) * np.expm1(Vbc / (n * Vt)))

    return Ic * (1 + Vce / Va)

def ic_curve_fitting(dataframe, model):
    voltage = dataframe["Vce"]
    current = dataframe["Ic"]

    return curve_fit(
        model,
        voltage,
        current,
        p0=[1.1, np.log(1e-18), np.log(1), 50],
        bounds=(
            [1, np.log(1e-30), np.log(0.01), 1],
            [2, np.log(1e-5), np.log(10000), 10000]
        ),
        maxfev=2000000
    )

def main():
    data = df_from_csv(raw_data_location)
    print(data)
    Vce = data["Vce"] #in V
    Ic = data["Ic"]*1e3 # in A
    print(Vce)
    print(Ic)

    plt.figure()
    plt.plot(Vce, Ic)
    plt.xlabel("V_ce [V]")
    plt.ylabel("I_c [mA]")
    plt.title("Lab 4 BJT I-V Curve [Vbe = 0.8V]")

    Ib = 0.000002
    Ic = 0.000143
    gain = calc_gain(Ib, Ic)
    print(f"\nGain = {round(Ic*1e3,4)}/{round(Ib*1e3,4)} = {gain}\n")

    # Calculate forward alpha from known beta
    beta_F = gain
    alpha_F = beta_F / (beta_F + 1)

    print(f"Forward Beta = {beta_F:.3f}")
    print(f"Forward Alpha = {alpha_F:.6f}\n")

    popt, pcov = ic_curve_fitting(data, bjt_Ic_model)

    Ic_predicted = bjt_Ic_model(Vce, *popt)

    r2 = r2_score(data["Ic"], Ic_predicted)
    print(f"R^2 Score: {r2}")

    # Extract fitted parameters
    n_fit = popt[0]
    Is_fit = np.exp(popt[1])
    beta_R_fit = np.exp(popt[2])
    alpha_R_fit = beta_R_fit / (beta_R_fit + 1)
    Va_fit = popt[3]

    print(f"\nn = {n_fit:.3f}")
    print(f"Is = {Is_fit:.6e} A")
    print(f"Alpha_R = {alpha_R_fit:.6f}")
    print(f"Va = {Va_fit:.3f} V\n")

    data_spice = df_from_csv(spice_data_location)
    print(data_spice)

    Vce_spice = data_spice["V2"]
    Ic_spice = data_spice["Ic(Q1)"] * 1e3

    plt.figure()
    plt.plot(Vce, data["Ic"] * 1e3, 'o', label="Experimental Data")
    plt.plot(Vce_spice, Ic_spice, '-', label="LTspice Data")

    plt.xlabel("V_ce [V]")
    plt.ylabel("I_c [mA]")
    plt.title("Experimental vs. LTspice BJT I-V Curve")
    plt.legend()

    Vce_calc = np.linspace(Vce.min(), Vce.max(), 300)
    Ic_calc = bjt_Ic_model(Vce_calc, *popt)

    plt.figure()
    plt.plot(Vce, data["Ic"] * 1e3, 'o', label="Experimental Data")
    plt.plot(Vce_spice, Ic_spice, '-', label="LTspice Data")
    plt.plot(Vce_calc, Ic_calc * 1e3, '.', label="Calculated Data")

    plt.xlabel("V_ce [V]")
    plt.ylabel("I_c [mA]")
    plt.title("Experimental vs. LTspice BJT I-V Curve")
    plt.legend()

    simulated_results = pd.DataFrame({
        "Vce (V)": Vce_calc,
        "Ic (A)": Ic_calc,
        "Ic (mA)": Ic_calc * 1e3
    })
    print(simulated_results)
    simulated_results.to_csv("Lab4_BJTs/bjt_calculated_results.csv", index=False)


main()
# plt.show()
