import pathlib
import pandas as pd
import numpy as np
from datetime import datetime

def parse_spe(filename):
    p = pathlib.Path(filename)
    with p.open('r') as outfile:
        buffer = outfile.readlines()

    data = []

    time_idx = 0
    data_idx = 0
    roi_idx = 0
    roi_count = 0

    for line in buffer:
        data_line = line.removeprefix('A004').removesuffix('\n')
        strip_empty = filter(None, data_line.split(' '))
        words = list(strip_empty)
        if words == ['$MEAS_TIM:']:
            time_idx = len(data) + 1
        if words == ['$DATA:']:
            data_idx = len(data) + 2
        if words == ['$ROI:']:
            roi_idx = len(data) + 2
        #print(words)
        data.append(words)

    channels = int(data[data_idx-1][1])
    live_time = data[time_idx][0]
    real_time = data[time_idx][1]
    
    counts = pd.Series(index=range(channels))
    counts.attrs = {'Live Time': live_time,
                    'Real Time': real_time,
                    'Channels': channels}
    for i in range(0, channels + 1):
        counts[i] = int(data[i + data_idx][0])
    
    roi_count = int(data[roi_idx-1][0])
    rois = pd.DataFrame(columns=range(roi_count), index=['left','right'])
    for i in range(0, roi_count):
        rois[i] = np.array(data[roi_idx+i], dtype=np.int32)
        
    return counts, rois

def parse_iec(filename):
    p = pathlib.Path(filename)
    
    with p.open('r') as outfile:
        buffer = outfile.readlines()
    data = []

    spare_idx = 0
    user_idx = 0
    
    for line in buffer:
        data_line = line.removeprefix('A004').removesuffix('\n')
        strip_empty = filter(None, data_line.split(' '))
        words = list(strip_empty)
        if words == ['USERDEFINED']:
            user_idx = len(data)
        if words == ['SPARE']:
            spare_idx = len(data)
        data.append(words)
    
    det_desc = data[0][0]
    live_time = float(data[1][0])
    real_time = float(data[1][1])
    channels = int(data[1][2])
    date_str = data[2][0]
    time_str = data[2][1]
    combined_str = date_str + ' ' + time_str
    time = datetime.strptime(combined_str, '%d/%m/%y %H:%M:%S')
    
    counts = pd.Series(index=range(channels))
    
    for i in range(user_idx + 1, len(data)):
        base = int(data[i][0])
        for j in range(0, 5):
            counts[base + j] = float(data[i][j + 1])
    
    counts.attrs = {'Detector': det_desc,
                    'Time': time,
                   'Live Time': live_time,
                   'Real Time': real_time,
                   'Channels': channels}
    return counts