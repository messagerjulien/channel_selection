##### EXPLOITATION DES FICHIERS FORECAST #####

import time
import json
import epygram  # noqa: I002
import numpy as np
import pandas as pd

from odb_toolbox.odb_file_reader import profile_listing
from pressure_from_coef import get_pressure_profile
from collocalisation import get_location


with open('odb_toolbox/config_odb.json') as f:
        d = json.load(f)
        print(d)

fa_dir = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']}{d['day']}T{d['time']}00A/forecast/'

# path
#fa_dir = "/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']}29T0600A/forecast/"
fa_file = "historic.arpege.tl1798-c22+0000:00.fa"
#clim_fa_path = Path("/cnrm/obs/data1/alixs/spaceradar/data/forcast_model/clim_arpege.tl1798.01.m01.fa") 
# original climat exp path: /cnrm/obs/data1/borderiesm/NO_SAVE/arpege/clim/clim_arpege.tl1798.01.m01
#data_path = Path("/cnrm/obs/data1/alixs/spaceradar/data/forcast_model/historic.arpege.tl1798-c22+0003:00.fa.pkl")
#orbit_traj_path = Path("/cnrm/obs/data1/alixs/spaceradar/data/inst_DPR/raw_obs/hdf5.dpr000.txt")


def store_fields(fa_dir, fa_file, profile_list):
    start_time = time.time()
    myfile = epygram.formats.resource(fa_dir+fa_file, 'r')
    lons, lats = myfile.geometry.get_lonlat_grid()
    fa_list = []
    
    #xloc yloc is the location in the .fa file, real_lat and real_lon the coordinates of .fa file (forecast)
    # profile_list are all the lat lon from the screening (obs)
    for pr_lat, pr_lon in zip(profile_list[0], profile_list[1]):
        xloc, yloc = get_location(lats, lons, pr_lat, pr_lon)
        fa_lat = lats[xloc, yloc]
        fa_lon = lons[xloc, yloc]
        fa_list.append([xloc, yloc, fa_lat, fa_lon])
    
    
    
    lats_list=[]
    lons_list=[]
    lvls_list=[]
    P_profile=[]
    Q_profile=[]
    T_profile=[]

    data = []
    
    #étape 1 : rajouter les lats lons
    for k in range(len(fa_list)):
        xloc, yloc, fa_lat, fa_lon = fa_list[k]

        lats_list.append([fa_lat]*105)
        lons_list.append([fa_lon]*105)
    

        lvls_list.append(list(range(1, 106)))

    lats_list = np.stack(lats_list, axis=-1)
    lons_list = np.stack(lons_list, axis=-1)
    lvls_list = np.stack(lvls_list, axis=-1)    
    lats_list = np.concatenate(lats_list)
    lons_list = np.concatenate(lons_list)
    lvls_list = np.concatenate(lvls_list)

    #étape 2 : calculer les pressions
    field = myfile.readfield("SURFPRESSION")
    if field.spectral :
        field.sp2gp()
        print(time.time() - start_time, "spectrallll")
    surfpression = field.getdata()
    for k in range(len(fa_list)):
        xloc, yloc, _, _ = fa_list[k]
        P_profile.append(get_pressure_profile(surfpression, [xloc, yloc]))
    P_profile = np.stack(P_profile, axis=-1)
    P_profile = np.concatenate(P_profile)

    #étape 3 : récupérer humi et temp
    for level in range(1, 106):
        #HUMI.SPECIFI
        field = myfile.readfield(f"S{level:03d}HUMI.SPECIFI")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        for k in range(len(fa_list)):
            xloc, yloc, _, _ = fa_list[k]

            Q_profile.append(floor[xloc, yloc])

        #TEMPERATURE
        field = myfile.readfield(f"S{level:03d}TEMPERATURE")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        for k in range(len(fa_list)):
            xloc, yloc, _, _ = fa_list[k]

            T_profile.append(floor[xloc, yloc])
    
    #étape 4 : sauvegarder
    for k in range(len(lons_list)):
        data.append([lats_list[k], lons_list[k], lvls_list[k], P_profile[k], Q_profile[k], T_profile[k]])
    df = pd.DataFrame(data, columns=["lat", "lon", "level", "pression", "humidity", "temperature"])
    df.to_csv(fa_dir+"profile_PQT.csv", index=False)
    np.savetxt(fa_dir+"profile_list.txt", fa_list)
    print(time.time() - start_time, "endddd")

profile_list = profile_listing()
store_fields(fa_dir, fa_file, profile_list)
