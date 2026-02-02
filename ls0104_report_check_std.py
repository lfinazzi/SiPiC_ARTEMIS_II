# -*- coding: utf-8 -*-
"""
Created on Tue Jun 25 13:10:21 2024

@author: lucas
"""

import numpy as np
import matplotlib.pyplot as plt

file = "/home/finazzi/Documents/ARTEMIS/tests/20250509_final_tests_after_coating_and_shaker_UNSAM/data/20250509_ls0104_stdTest_0.txt"

# CAREFUL! ADC values are out of order! In report, if it says 0, it measn
# ADC1 in schematic. If it says 1, it means ADC 0! Why did they design it like
# this?
adc_gain = [1 + 100/2.2, 1 + 470/51, 1]  # adc values on board LS0104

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

vdd1 = vdd_data_int1 * 2.5 / 4096 / ( 51 / (470 + 51) )
vdd2 = vdd_data_int2 * 2.5 / 4096 / ( 51 / (470 + 51) )

temp = temp_data_int1 * 0.0625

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


vref = 2.5
max_counts = 4096

# current shunt R
Rshunt_isipm = 10E3

# current percentage measured
iperc = 0.2

# V sipm voltage divider
R5 = 40E6
R6 = 3E6

# Temp R
Rtemp = 1E3

#used this list in first test with 1k resistor
LED_c_max = 23E-3

# to use when SiPM load is 2k2 R
#LED_counts = [0x0014, 0x0028, 0x003C, 0x0050,
#              0x0064, 0x0078, 0x008C, 0x00A0,
#              0x00B4, 0x00C8, 0x00DC, 0x00F0,
#              0x0104, 0x0118, 0x012C, 0x0140,
#              0x0154, 0x0168, 0x017C, 0x0190,
#              0x01A4]
#LED_counts = [ i / 2 for i in LED_counts ]

# to use when SiPM load is SiPM
LED_c_max = 23E-3
LED_counts = [0x010B, 0x011C, 0x012E, 0x0140,
              0x0152, 0x0164, 0x0175, 0x0187,
              0x0199, 0x01AB, 0x01BD, 0x01CE,
              0x01E0, 0x01F2, 0x0204, 0x0216,
              0x0227, 0x0239, 0x024B, 0x025D,
              0x026F]

LED_counts_hex = [ hex(int(i)) for i in LED_counts ]

i_LED = [ LED_c_max * i / 4096 * 1E3 for i in LED_counts ]

for i in range(0, len(data), 23):   # 3 measurements + 20 sipm measurements
    
    temp_num  = data[i] * vref / max_counts
    vsipm_num = data[i + 1] / adc_gain[adc[i + 1]] * vref / max_counts * (1 + R5/R6)
    vled_num = data[i + 2] * vref / max_counts
    
    temp.append(temp_num * 1E6 / Rtemp) # in K
    vsipm.append(vsipm_num)
    vled.append(vled_num)
    
    isipm_num = 0
    for j in range(20):
        isipm_num += data[i + 3 + j] * vref / max_counts
    
    isipm_num /= 20     # divides mean by 20 (number of points)
    isipm_num /= (iperc * Rshunt_isipm)
    isipm_num /= adc_gain[adc[i + 3]]
    
    #isipm.append(isipm_num - vsipm_num / (R5 + R6))
    isipm.append(isipm_num - vsipm_num / (R5 + R6))

isipm = [i * 1E6 for i in isipm]

# Temperature vs measurement number
plt.figure(1)
plt.plot(temp)
plt.xlabel("Measurement number")
plt.ylabel("Temperature [K]")

# V SiPM vs LED current
plt.figure(2)
plt.plot(vsipm)
plt.xlabel("LED step")
plt.ylabel("SiPM bias [V]")

# LED IV curve
plt.figure(3)
#plt.plot(vled)
plt.plot(i_LED, vled)
plt.xlabel("LED Current [mA]")
plt.ylabel("LED Voltage [V]")

# SiPM II curve
plt.figure(4)
plt.plot(i_LED, isipm)
#plt.yscale("log")
plt.xlabel("LED current [mA]")
plt.ylabel("SiPM current [uA]")


#%% SMU measurements for cenicero to compare to LS0104 measurements

"""
i_LED_smu = np.linspace(0.1, 2.1, 11)
vled_smu = [0.67, 0.71, 0.726, 0.74, 0.75, 0.757, 0.76, 0.77, 0.775, 0.78, 0.784]
isipm_smu = [3.4, 3.55, 3.8, 4.1, 4.4, 4.8, 5.2, 5.6, 6, 6.4, 6.9]

vled_smu = [i for i in vled_smu] # if impedance is 50 ohm, 50% voltage is in switch

plt.figure(3)
plt.plot(i_LED_smu, vled_smu, label="SMU")
plt.legend()


plt.figure(4)
plt.plot(i_LED_smu, isipm_smu, label="SMU")
plt.legend()
"""








