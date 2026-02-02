#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Sep 23 13:28:46 2025

@author: finazzi
"""

import numpy as np

def current(val):
    return val * 3.3 / 4096 / (Rsense * G)

file = "/home/finazzi/Documents/ARTEMIS/decoding/20250923_earth_after_integration/pab_report.txt"

# these are samples of every domain in the ls_dump.txt file
# in PAB #1 report (AA 01 AA)
# format: LS02 (72), LS0104 12V (17), LS01 12V (18), 
#         LS0104 3V3 (19), LS01 3V3 (1A)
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
            
header_hex = rep_hex[:3]

Rsense = 0.082
G = 200

ls02_3v3   = []
ls01_3v3   = [] 
ls0104_3v3 = []
ls01_12v   = []
ls0104_12v = []

for i in range(0, len(rep_hex[3:]), 15):
    ls02_3v3.append( (int(rep_hex[3:][i+1], 16) << 8) | int(rep_hex[3:][i+2],16) )
    ls01_3v3.append( (int(rep_hex[3:][i+13], 16) << 8) | int(rep_hex[3:][i+14],16) )
    ls0104_3v3.append( (int(rep_hex[3:][i+10], 16) << 8) | int(rep_hex[3:][i+11],16) )
    ls01_12v.append( (int(rep_hex[3:][i+7], 16) << 8) | int(rep_hex[3:][i+8],16) )
    ls0104_12v.append( (int(rep_hex[3:][i+4], 16) << 8) | int(rep_hex[3:][i+5],16) )

ls02_3v3   = [ current(i) for i in ls02_3v3 ]
ls01_3v3   = [ current(i) for i in ls01_3v3 ]
ls0104_3v3 = [ current(i) for i in ls0104_3v3 ]
ls01_12v   = [ current(i) for i in ls01_12v ]
ls0104_12v = [ current(i) for i in ls0104_12v ]


#%%

print(f"Rail            current [mA]")
print("--------------------------------")
print(f"LS02 3V3        {round(np.mean(ls02_3v3)*1000, 1)}")
print(f"LS01 3V3        {round(np.mean(ls01_3v3)*1000, 1)}")
print(f"LS0104 3V3      {round(np.mean(ls0104_3v3)*1000, 1)}")
print(f"LS01 12V        {round(np.mean(ls01_12v)*1000, 1)}")
print(f"LS0104 12V      {round(np.mean(ls0104_12v)*1000, 1)}")





