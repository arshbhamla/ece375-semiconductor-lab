
import os
import pyvisa
import time
import pandas as pd
import threading
import numpy
import csv



# setup 
ktbin = r"C:\Program Files\IVI Foundation\VISA\Win64\ktvisa\ktbin"
iobin = r"C:\Program Files\Keysight\IO Libraries Suite\bin"
os.add_dll_directory(ktbin)
os.add_dll_directory(iobin)

rm = pyvisa.ResourceManager(ktbin + r"\ktvisa32.dll")

all_addresses = rm.list_resources()
print(all_addresses)



# connection parameters
def connect(addr):
    inst = rm.open_resource(addr)
    inst.timeout = 20000            # ms
    inst.read_termination = "\n"
    inst.write_termination = "\n"
    return inst




# info about connections
instrument_addresses = []
instrument_ping_response = []
instrument_names = []


for addr in all_addresses:
    try:
        inst = rm.open_resource(addr)
        instrument_addresses.append(addr)
        query = inst.query("*IDN?").strip()
        instrument_ping_response.append(query)
        id_parts = query.split(",")
        instrument_names.append(id_parts[1])
        inst.close()
    except pyvisa.errors.VisaIOError as e:
        print(f"Failed to connect to {addr}: {e}")


    


for i in range(len(instrument_addresses)):
    print("\nDevice Name: " + instrument_names[i] + "\nDevice Address: " + instrument_addresses[i] + "\n")






# device map
# this part has to be manually mapped using the device name and address provided above
multimeter = connect(instrument_addresses[0])
power_supply = connect(instrument_addresses[1])

print(f"Multimeter: {multimeter}")
print(f"Power Supply Unit: {power_supply}")



# general testing parameters
Id_max = 1
Ig_max = 0.1

# channel 1 for V_GS
# channel 2 for V_DS
power_supply.write(f"INST:NSEL 1")
power_supply.write(f"VOLT 0")
power_supply.write(f"CURR {Ig_max}")

power_supply.write(f"INST:NSEL 2")
power_supply.write(f"VOLT 0")
power_supply.write(f"CURR {Id_max}")



# Initialize CSV files
os.makedirs("Lab5_MOSFETs", exist_ok=True)

# with open("Lab5_MOSFETs/lab5_pt1_output.csv", "w", newline="") as f:
#     writer = csv.writer(f)
#     writer.writerow(["V_DS", "V_GS", "I_D"])

with open("Lab5_MOSFETs/lab5_pt2_output.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["V_DS", "V_GS", "I_D"])



# part 1 is Id vs Vds with a set Vgs
Vg = 3.5
Vds_max = 2.5
Vds_min = 0
step_size = 10e-3 # 5mV step size
points = int((Vds_max - Vds_min) / step_size)
Vds = numpy.linspace(Vds_min, Vds_max, points + 1)

# channel 1 for V_GS
# channel 2 for V_DS
# power_supply.write(f"INST:NSEL 1")
# power_supply.write(f"VOLT {Vg}")

# power_supply.write(f"INST:NSEL 2")
# power_supply.write(f"VOLT 0")


# # data for pt 1
# multimeter_id_pt1 = []
# power_supply_vgs_pt1 = []
# power_supply_vds_pt1 = []


# for i in range(points):
#     vds_i = Vds[i]
#     vgs_i = Vg
#     power_supply_vds_pt1.append(vds_i)
#     power_supply_vgs_pt1.append(vgs_i)

#     power_supply.write(f"INST:NSEL 2")
#     power_supply.write(f"VOLT {vds_i}")
#     power_supply.write("OUTP ON")

#     power_supply.write(f"INST:NSEL 1")
#     power_supply.write("OUTP ON")

#     time.sleep(0.01) # in seconds

#     id_i = multimeter.query(f"MEAS:CURR:DC?")
#     multimeter_id_pt1.append(id_i)

#     # Immediately save measurement to CSV
#     with open("Lab5_MOSFETs/lab5_pt1_output.csv", "a", newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow([vds_i, vgs_i, float(id_i.strip())])

#     print(f"Vds = {vds_i}V\nVgs = {vgs_i}V\nId = {float(id_i)*1000}mA")

#     power_supply.write(f"INST:NSEL 1")
#     power_supply.write("OUTP OFF")
#     power_supply.write(f"INST:NSEL 2")
#     power_supply.write("OUTP OFF")

#     if float(id_i.strip()) > Id_max:
#         break

#     print("\n\n")
#     time.sleep(0.01)

# power_supply.write(f"INST:NSEL 1")
# power_supply.write(f"VOLT 0")

# power_supply.write(f"INST:NSEL 2")
# power_supply.write(f"VOLT 0")





# pt 2 is Vgs vs Id, not yet sure about Vds
Vd = 3
Vgs_region1 = 4
Vgs_region2 = 2
Vgs = numpy.arange(Vgs_region1, Vgs_region2, -0.01)



# Vgs_max = 0.8
# Vgs_middle = 0.5
# Vgs_min = 0
# log_step = 1e-1
# points = int((Vgs_max - Vgs_min) / log_step)
# Vgs = numpy.linspace(Vgs_min, Vgs_max, points + 1)

# data for pt 1
multimeter_id_pt2 = []
power_supply_vgs_pt2 = []
power_supply_vds_pt2 = []

power_supply.write(f"INST:NSEL 2")
power_supply.write(f"VOLT {Vd}")


for i in range(len(Vgs)-1):
    vds_i = Vd
    vgs_i = Vgs[i]
    power_supply_vds_pt2.append(vds_i)
    power_supply_vgs_pt2.append(vgs_i)

    power_supply.write(f"INST:NSEL 1")
    power_supply.write(f"VOLT {vgs_i}")
    power_supply.write("OUTP ON")

    power_supply.write(f"INST:NSEL 2")
    power_supply.write("OUTP ON")

    time.sleep(0.01) # in seconds

    id_i = multimeter.query(f"MEAS:CURR:DC?")
    multimeter_id_pt2.append(id_i)

    # Immediately save measurement to CSV
    with open("Lab5_MOSFETs/lab5_pt2_output.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([vds_i, vgs_i, float(id_i.strip())])

    print(f"Vds = {vds_i}V\nVgs = {vgs_i}V\nId = {float(id_i)*1000}mA")

    power_supply.write(f"INST:NSEL 1")
    power_supply.write("OUTP OFF")
    power_supply.write(f"INST:NSEL 2")
    power_supply.write("OUTP OFF")

    if float(id_i.strip()) > Id_max:
        break

    print("\n\n")
    time.sleep(0.01)

power_supply.write(f"INST:NSEL 1")
power_supply.write(f"VOLT 0")

power_supply.write(f"INST:NSEL 2")
power_supply.write(f"VOLT 0")









# results_pt1 = {
#     "V_DS": power_supply_vgs_pt1,
#     "V_GS": power_supply_vds_pt1,
#     "I_D": multimeter_id_pt1
# } 
results_pt2 = {
    "V_DS": power_supply_vgs_pt2,
    "V_GS": power_supply_vds_pt2,
    "I_D": multimeter_id_pt2
} 

# results_pt1 = pd.DataFrame(results_pt1)
results_pt2 = pd.DataFrame(results_pt2)


# print(results_pt1)
print(results_pt2)
