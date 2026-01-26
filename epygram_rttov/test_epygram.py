import sys
import os.path
from pathlib import Path
from typing import Dict, Tuple

import epygram  # noqa: I002
import numpy as np
import pandas as pd
from epygram.extra import usevortex as vtx  # noqa: I002
import matplotlib.pyplot as plt

# path
fa_dir = Path("/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/20250629T0600A/forecast/")
fa_path = Path("/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/20250629T0600A/forecast/historic.arpege.tl1798-c22+0000:00.fa")
clim_fa_path = Path("/cnrm/obs/data1/alixs/spaceradar/data/forcast_model/clim_arpege.tl1798.01.m01.fa") 
# original climat exp path: /cnrm/obs/data1/borderiesm/NO_SAVE/arpege/clim/clim_arpege.tl1798.01.m01
data_path = Path("/cnrm/obs/data1/alixs/spaceradar/data/forcast_model/historic.arpege.tl1798-c22+0003:00.fa.pkl")
orbit_traj_path = Path("/cnrm/obs/data1/alixs/spaceradar/data/inst_DPR/raw_obs/hdf5.dpr000.txt")


myfile = epygram.formats.resource(fa_path, 'r')    
print(f"Successfuly load forcast file: '{fa_path}'")


def locator(lons, lats, location):
    """Put every value of the field to 0 except for the closest point to the one given location, where it is put to 1."""
    distance = 10**200
    x, y = location
    for i in range(len(lons)):
        for j in range(len(lons[0])):
            new_distance = ((lons[i][j] - x)**2 + (lats[i][j] - y)**2)**(1/2)
            if new_distance < distance :
                distance = new_distance
                indices = [i, j]
                approximated_location = [lons[indices[0]][indices[1]], lats[indices[0]][indices[1]]]
    print(indices, approximated_location)
    return indices, approximated_location

def find_nearest(lons, lats, value):
    array = np.asarray(array)
    idx = (np.abs(lons - value)).argmin()
    return idx, array[idx]
    
profile = []

myfile.listfields()
lons, lats = myfile.geometry.get_lonlat_grid()
wanted_location = (45.31181, 6.08547)
#indices, approximated_location = find_nearest(lons, lats, wanted_location)
indices = [972, 2359]
#field = myfile.readfield("CLSTEMPERATURE")

for level in range(1, 106):
    if os.path.isfile(fa_dir/f"S{level:03d}TEMPERATURE.txt"):
        print("file already exists !")
        floor = np.loadtxt(fa_dir/f"S{level:03d}TEMPERATURE.txt")
    else :
        field = myfile.readfield(f"S{level:03d}TEMPERATURE") #S105
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        array = np.array(floor)
        np.savetxt(fa_dir/"S{level:03d}TEMPERATURE.txt", array)
    profile.append(floor[indices[0]][indices[1]])

field = myfile.readfield(f"CLSTEMPERATURE")
floor = field.getdata()
array = np.array(floor)
profile.append(floor[indices[0]][indices[1]])


plt.plot(profile[::-1], list(range(106, 0, -1)))
plt.show()


