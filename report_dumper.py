# -*- coding: utf-8 -*-
"""
Created on Mon Sep 22 17:11:43 2025

@author: lucas
"""

import numpy as np

class frame:
    def __init__(self, crc, apid, timestamp, data):
        self.crc = crc
        self.apid = apid
        self.timestamp = timestamp   
        self.data = data
        
    def print_frame(self):
        print(f"CRC: {self.crc}, APID: {self.apid}, timestamp: {self.timestamp}")
        for i in range(0, len(self.data), 16):
                print(" ".join(self.data[i:i+16]))
        

home_path = "/home/finazzi/Documents/ARTEMIS/decoding/20250923_earth_after_integration/"
data_path = home_path + "20250922_atenea_full_data.csv"
data = np.genfromtxt(data_path, delimiter=',', dtype=None, encoding='utf-8')


#%% import all frames with header and data
frames = []
for i in range(1, len(data)):
    current_data = data[i].split("\t")
    crc = int(current_data[2], 2)
    apid = int(current_data[6], 2)
    timestamp = int(current_data[10], 2)
    
    data_bits_v = current_data[19:][:-1]
    data_bits = ""
    for i in range(len(data_bits_v)):
        data_bits += data_bits_v[i]
        
    bytes_list = [data_bits[i:i+8] for i in range(0, len(data_bits), 8)]

    # Convert each chunk to hex
    data_hex = np.array([format(int(b, 2), '02X') for b in bytes_list])    
    
    frames.append(frame(crc, apid, timestamp, data_hex))
    
    
#%% select LabOSat frames

ls_frames = []

for i in range(len(frames)):
    if frames[i].apid == 2:
        ls_frames.append(frames[i])
        
        
#%% frames separated per timestamp

previous_ts = ls_frames[0].timestamp
ls_frames_timetagged = [[ls_frames[0]]]
index = 0

for i in range(1, len(ls_frames)):
    current_ts = ls_frames[i].timestamp
    
    if(current_ts == previous_ts):
        ls_frames_timetagged[index].append(ls_frames[i])
    else:
        ls_frames_timetagged.append([ls_frames[i]])
        index += 1

    previous_ts = current_ts        

#%% get first report with CRC = 0 in every timestamp
    
def hasData(frame):
    for i in range(len(frame.data)):
        if frame.data[i] != '00':
            return True
    return False

ls_frames_final = [0 for i in range(len(ls_frames_timetagged))]

for i in range(len(ls_frames_timetagged)):
    for j in range(len(ls_frames_timetagged[i])):
        curr_frame = ls_frames_timetagged[i][j]
        if curr_frame.crc == 0 and hasData(curr_frame):
            ls_frames_final[i] = ls_frames_timetagged[i][j]
                
# there will be zeros where there were no CRC = 0 packages with data
# so in these spots, we will include either (user defined):
#   1. 74B padding
#   2. 74B data, irrespective of CRC value
                
#%%
           
# 0 to include empty frames, 1 to include CRC = 1 reports
padding = 0

for i in range(len(ls_frames_final)):
    if padding == 1 and ls_frames_final[i] == 0:
        data = np.array([format(int('0000', 2), '02X') for i in range(74)])
        ls_frames_final[i] = frame(1, 2, 0, data)
    if padding == 0 and ls_frames_final[i] == 0:
        for j in range(len(ls_frames_timetagged[i])):
            if hasData(ls_frames_timetagged[i][j]):
                ls_frames_final[i] = ls_frames_timetagged[i][j]
                
# adds empy frames to all the timestamps which still have no frame when
# padding == 0
                
for i in range(len(ls_frames_final)):
    if ls_frames_final[i] == 0:
        data = np.array([format(int('0000', 2), '02X') for i in range(74)])
        ls_frames_final[i] = frame(1, 2, 0, data)
       
                
#%% hex dump all data, 32B per line

hex_contiguous = []
for i in range(len(ls_frames_final)):
    for j in range(len(ls_frames_final[i].data)):
        hex_contiguous.append(ls_frames_final[i].data[j])

# Write to file with 32 bytes per line
with open(home_path + "ls_dump.txt", "w") as f:
    for i in range(0, len(hex_contiguous), 32):
        line = " ".join(hex_contiguous[i:i+32])
        f.write(line + "\n")