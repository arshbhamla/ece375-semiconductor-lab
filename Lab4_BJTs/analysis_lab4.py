import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.special import lambertw
from sklearn.metrics import r2_score

raw_data_location = r"C:\Users\Public\Projects\375-labs\Lab4_BJTs\ECE375_lab4_raw_data.csv"

def df_from_csv(file_location):
    return pd.read_csv(file_location)

def calc_gain(Ib, Ic):
    return Ic / Ib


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
    plt.title("Lab 4 BJT I-V Curve [Vbe = 5.80V]")

    Ib = 0.000002
    Ic = 0.000143
    gain = calc_gain(Ib, Ic)
    print(f"\nGain = {round(Ic*1e3,4)}/{round(Ib*1e3,4)} = {gain}\n")



main()
# plt.show()