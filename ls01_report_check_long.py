# -*- coding: utf-8 -*-
"""
Created on Tue Jun 25 13:10:21 2024

@author: lucas
"""

import numpy as np
import matplotlib.pyplot as plt

file = "/home/finazzi/Documents/ARTEMIS/tests/20250509_final_tests_after_coating_and_shaker_UNSAM/data/20250512_ls01_longTest_1.txt"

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
    

# expected SiPM report lengths
# 21 LED steps * (1 Temp + 1 V SiPM + 1 V LED + 20 SiPM current) * 2B 
# per measurement * 2 SiPMs
expected_sipm = 21 * (1 + 1 + 1 + 20) * 2 * 2

sipm0_start = 10

rep0 = rep_hex[sipm0_start:]

report = rep0
    
#%% automatic reading of all magnitudes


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
isipm = []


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

# Temp R
Rtemp = 1E3#6490


length = len(data)

for i in range(0, len(data), 3):
    
    temp_num  = data[i] * vref / max_counts
    vsipm_num = data[i + 1] / adc_gain[adc[i + 1]] * vref / max_counts * (1 + R5/R6)
    isipm_num = data[i + 2] / adc_gain[adc[i + 2]] * vref / max_counts
    
    temp.append(temp_num * 1E6 / Rtemp) # in K
    vsipm.append(vsipm_num)
    
    isipm_num /= (iperc * Rshunt_isipm)
    
    isipm.append(isipm_num - vsipm_num / (R5 + R6))
    
    print(i)
    
#%%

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




#%%







