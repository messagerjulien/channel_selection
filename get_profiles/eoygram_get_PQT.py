##### EXPLOITATION DES FICHIERS FORECAST #####

import time
import json
import epygram  # noqa: I002
import numpy as np
import pandas as pd

from odb_toolbox.odb_file_reader import profile_listing
from pressure_from_coef import get_pressure_profile
from collocalisation import get_location


### CONFIG ###
with open('configurations/config_profile.json') as f:
        d = json.load(f)
        print(d)


### PATH ###
#fa_dir = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']}{d['day']}T{d['time']}00A/forecast/'
fa_file = "historic.arpege.tl1798-c22+0000:00.fa"


### FUNCTIONS ###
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
    
    np.savetxt(fa_dir+"profile_list.txt", fa_list)
    print(f'filesaved in {fa_dir}')
    
    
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
    print(f"stored in {fa_dir}")
    print(time.time() - start_time, "endddd")

 
def multiple_store_fields(month_list, day_list, reseau_list):
    for month in month_list:
        for day in day_list :
            for reseau in reseau_list:
                fa_dir = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{month:02}{day:02}T{reseau:02}00A/forecast/'
                profile_list = profile_listing(month, day, reseau)
                store_fields(fa_dir, fa_file, profile_list)

#profile_list = profile_listing()
#store_fields(fa_dir, fa_file, profile_list)

#multiple_store_fields(d['month'], d['day'], d['time'])

def verify_humidity(filedir):
    dataframe = pd.read_csv(filedir)
    list_humidity = []
    for k in range(len(dataframe.humidity)):
        if dataframe.humidity[k]< 1.e-10 :
            print('negative value found')
            list_humidity.append(1.e-10)
        else : 
            list_humidity.append(dataframe.humidity[k])
    print("wait")
    data = []
    for k in range(len(list_humidity)):
        data.append([dataframe.lat.values[k], dataframe.lon.values[k], dataframe.level.values[k], dataframe.pression.values[k], list_humidity[k], dataframe.temperature.values[k]])
    new_dataframe = pd.DataFrame(data, columns=["lat", "lon", "level", "pression", "humidity", "temperature"])
    new_dataframe.to_csv(filedir, index=False)

def multiple_verify_humidity(month_list, day_list, reseau_list):
    for month in month_list:
        for day in day_list :
            for reseau in reseau_list:
                fa_dir = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{month:02}{day:02}T{reseau:02}00A/forecast/'
                verify_humidity(fa_dir+"profile_PQT.csv")

multiple_verify_humidity(d['month'], d['day'], d['time'])
#verify_humidity('./profile_PQT.csv')