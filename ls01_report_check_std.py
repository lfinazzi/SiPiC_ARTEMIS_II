# -*- coding: utf-8 -*-
"""
Created on Tue Jun 25 13:10:21 2024

@author: lucas
"""

import numpy as np
import matplotlib.pyplot as plt

file = "/home/finazzi/Documents/ARTEMIS/tests/20250715_UNLP_tests_after_ls01_fw_update/data/amc_ls01_std_100ms_eor_ack_02.txt"
#file = "/home/finazzi/Documents/ARTEMIS/tests/20241031_final_DITL_integration/data/20241104/20241104_ls01_std_1"


# CAREFUL! ADC values are out of order! In report, if it says 0, it measn
# ADC1 in schematic. If it says 1, it means ADC 0! Why did they design ir like
# this?
adc_gain = [1 + 470/51, 1 + 1/100, 51/(470 + 51)]  # adc values on board M251


rep_hex = []
rep_int = []
with open(file) as f:
    lines = f.readlines()
    
    for i in range(len(lines)):
        lines_array = lines[i].strip('\n').split(' ')
        lines_hex_str = ["0x" + j for j in lines_array]
        lines_hex = [int(j, 16) for j in lines_hex_str]    
    
        for j in range(len(lines_hex)):
            rep_hex.append(lines_hex_str[j])
            rep_int.append(lines_hex[j])
            
header_hex = rep_hex[:5]

if(header_hex[0] == "0x81"):
    print("Start Byte OK")
    
dosims_start = 14
dosims_end = 20
vdd1_start = 20
vdd2_start = 60
    
dosims_data = rep_hex[dosims_start:dosims_end]    # 6 bytes for external dosimeters

dosims_c = ""
for i in range(6):
    dosims_c += dosims_data[i][2:]
    
dosim1_c = int("0x" + dosims_c[:3], 16)
dosim2_c = int("0x" + dosims_c[3:6], 16)
dosim3_c = int("0x" + dosims_c[6:9], 16)
dosim4_c = int("0x" + dosims_c[9:12], 16)
    
dosim1_vgs = 3*dosim1_c * 2.5 / 4096 - 12 * 51 / (51 + 15)
dosim2_vgs = 3*dosim2_c * 2.5 / 4096 - 12 * 51 / (51 + 15)
dosim3_vgs = 3*dosim3_c * 2.5 / 4096 - 12 * 51 / (51 + 15)
dosim4_vgs = 3*dosim4_c * 2.5 / 4096 - 12 * 51 / (51 + 15)


vdd_data1 = rep_hex[vdd1_start:vdd1_start + 2]
vdd_data_int1 = int(vdd_data1[0] + vdd_data1[1][2:], 16)
vdd_data2 = rep_hex[vdd2_start:vdd2_start + 2]
vdd_data_int2 = int(vdd_data2[0] + vdd_data2[1][2:], 16)

temp_data = rep_hex[vdd1_start + 2:vdd1_start + 4]
temp_data_int1 = int(temp_data[0] + temp_data[1][2:], 16)

temp = temp_data_int1 * 0.0625

vdd1 = vdd_data_int1 * 2.5 / 4096 / ( 51 / (470 + 51) )
vdd2 = vdd_data_int2 * 2.5 / 4096 / ( 51 / (470 + 51) )

print(f"Measured VDD1: {vdd1} V")
print(f"Measured VDD2: {vdd2} V")
print(f"Dosimeter readings:")
print(f"Dosim1 VGS: {dosim1_vgs}")
print(f"Dosim2 VGS: {dosim2_vgs}")
print(f"Dosim3 VGS: {dosim3_vgs}")
print(f"Dosim4 VGS: {dosim4_vgs}")
    
print(f"Temp LM74: {temp}")

# expected SiPM report lengths
# 21 LED steps * (1 Temp + 1 V SiPM + 1 V LED + 20 SiPM current) * 2B 
# per measurement * 2 SiPMs
expected_sipm = 21 * (1 + 1 + 1 + 20) * 2 * 2

sipm0_start = len(rep_int) - expected_sipm - 4      # 4 offset
sipm0_stop = sipm0_start + 966
sipm1_start = sipm0_stop
sipm1_stop = sipm1_start + 966

rep0 = rep_hex[sipm0_start:sipm0_stop]
rep1 = rep_hex[sipm1_start:sipm1_stop]

rep = [rep0, rep1]
    
#%% automatic reading of all magnitudes

sipm_num = 1

report = rep[sipm_num]

adc = []
data = []

for i in range(0, len(report), 2):
    datapoint_hex = report[i] + report[i + 1][2:]
    datapoint_12bit = int(datapoint_hex, 16) & 0xFFF
    adc_4bit = (int(datapoint_hex, 16) & 0xF000) >> 12
    
    adc.append(adc_4bit)
    data.append(datapoint_12bit)


temp = []
vsipm = []
vled = []
isipm = []

temp_c = []
vsipm_c = []
vled_c = []
isipm_c = []

#adc_gain = [1 + 1/100, 1 + 100/51, 51/(470 + 51)]     # adc values in board 3


# CAREFUL! ADC values are out of order! In report, if it says 0, it measn
# ADC1 in schematic. If it says 1, it means ADC 0! Why did they design ir like
# this?
adc_gain = [1 + 470/51, 1 + 1/100, 51/(470 + 51)]  # adc values on board M251


vref = 2.5
max_counts = 4096

# current shunt R
Rshunt_isipm = 10E3

# current percentage measured
iperc = 0.2

# V sipm voltage divider
R5 = 43.3E6
R6 = 3.03E6

# V sipm voltage divider
#R5 = 50.4E6
#R6 = 3.91E6

# Temp R
Rtemp = 1E3#6490


for i in range(0, len(data), 23):   # 3 measurements + 20 sipm measurements
    
    temp_num  = data[i] * vref / max_counts
    vsipm_num = data[i + 1] / adc_gain[adc[i + 1]] * vref / max_counts * (1 + R5/R6)
    vled_num = data[i + 2] * vref / max_counts
    
    temp.append(temp_num * 1E6 / Rtemp) # in K
    vsipm.append(vsipm_num)
    vled.append(vled_num)
    
    temp_c.append(data[i]) # in K
    vsipm_c.append(data[i + 1])
    vled_c.append(data[i + 2])
    isipm_c.append(data[i + 3])
    
    isipm_num = 0
    for j in range(20):
        isipm_num += data[i + 3 + j] * vref / max_counts
    
    isipm_num /= 20     # divides mean by 20 (number of points)
    isipm_num /= (iperc * Rshunt_isipm)
    isipm_num /= adc_gain[adc[i + 3]]
    
    isipm.append(isipm_num)# - vsipm_num / (R5 + R6))

isipm = [i * 1E6 for i in isipm]

# Temperature vs measurement number
plt.figure(1)
plt.plot(temp)
plt.xlabel("Measurement number")
plt.ylabel("Temperature [K]")

# V SiPM vs LED current
plt.figure(2)
plt.plot(vsipm)
plt.xlabel("Measurement number")
plt.ylabel("SiPM bias [V]")

# SiPM II curve
plt.figure(3)
plt.plot(isipm)
plt.xlabel("Measurement number")
plt.ylabel("SiPM current [uA]")










