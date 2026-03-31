##### EXPLOITATION DES FICHIERS FORECAST #####


import sys
import os.path
from pathlib import Path
from typing import Dict, Tuple

import epygram  # noqa: I002
import numpy as np
import pandas as pd
from epygram.extra import usevortex as vtx  # noqa: I002
import matplotlib.pyplot as plt

#from get_profiles.pressure_from_coef import convert_coefs, cwd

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
    y, x = location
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
#wanted_location = (45.31181, 6.08547)
#indices, approximated_location = find_nearest(lons, lats, wanted_location)
#indices = [972, 2359]
#wanted_location = (-39.81771, 51.42665)
#indices, approximated_location = locator(lons, lats, wanted_location)
indices = [1359, 1552]
"""
#field = myfile.readfield("SURFPRESSION")
#if field.spectral:
#    field.sp2gp()
#floor = field.getdata()
#array= np.array(floor)
#np.savetxt(fa_dir/"SURFPRESSION.txt", array)

ca, cb = convert_coefs(cwd)
surfpression = np.loadtxt(fa_dir/"SURFPRESSION.txt")
#alt_pression = ca + surfpression[indices] * cb

"""

def old_store_fields(parameter_name):
    for level in range(1, 106):
        if os.path.isfile(fa_dir/f"S{level:03d}{parameter_name}.txt"):
            print("file already exists !")
            floor = np.loadtxt(fa_dir/f"S{level:03d}{parameter_name}.txt")
        else :
            field = myfile.readfield(f"S{level:03d}{parameter_name}") #S105
            if field.spectral:
                field.sp2gp()
            floor = field.getdata()
            array = np.array(floor)
            np.savetxt(fa_dir/f"S{level:03d}{parameter_name}.txt", array)
            print(f"file {level} saved")
        profile.append(floor[indices[0]][indices[1]])

    np.savetxt(fa_dir/f"profile_indian_{parameter_name}.txt", profile)

import pandas as pd
from pressure_from_coef import get_pressure_profile
from collocalisation import get_location
import time

def store_fields(fa_path):
    start_time = time.time()
    myfile = epygram.formats.resource(fa_path, 'r')
    lons, lats = myfile.geometry.get_lonlat_grid()
    xloc, yloc = get_location(lats, lons, 30., 30.)
    real_lat = lats[xloc, yloc]
    real_lon = lons[xloc, yloc]
    
    lats_list=[]
    lons_list=[]
    lvls_list=[]
    P_profile=[]
    Q_profile=[]
    T_profile=[]

    data = []

    #étape 1 : rajouter les lats lons
    lats_list.extend([real_lat]*105)
    lons_list.extend([real_lon]*105)

    lvls_list.extend(list(range(1, 106)))

    #étape 2 : calculer les pressions
    field = myfile.readfield("SURFPRESSION")
    if field.spectral :
        field.sp2gp()
    surfpression = field.getdata()
    pression = get_pressure_profile(surfpression, [xloc, yloc])
    P_profile.extend(pression)

    #étape 3 : récupérer humi et temp
    for level in range(1, 106):
        #HUMI.SPECIFI
        field = myfile.readfield(f"S{level:03d}HUMI.SPECIFI")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        Q_profile.append(floor[xloc, yloc])

        #TEMPERATURE
        field = myfile.readfield(f"S{level:03d}TEMPERATURE")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        T_profile.append(floor[xloc, yloc])
    
    #étape 4 : sauvegarder
    for k in range(len(lons_list)):
        data.append([lons_list[k], lats_list[k], lvls_list[k], P_profile[k], Q_profile[k], T_profile[k]])
    df = pd.DataFrame(data, columns=["lat", "lon", "level", "pression", "humidity", "temperature"])
    df.to_csv("out.csv", index=False)
    print(time.time() - start_time)

        

#old_store_fields("TEMPERATURE")

store_fields(fa_path)

