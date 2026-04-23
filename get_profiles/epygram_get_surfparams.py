##### EXPLOITATION DES FICHIERS FORECAST #####

import time
import json
import epygram  # noqa: I002
import numpy as np
import pandas as pd


### CONFIG ###
with open('configurations/config_profile.json') as f:
        d = json.load(f)
        print(d)


### PATH ###
#pas renseigné car multi fonc
fa_file = "historic.arpege.tl1798-c22+0000:00.fa"


### FUNCTIONS ###
def get_surfparams(fa_dir, fa_file):
    start_time = time.time()
    myfile = epygram.formats.resource(fa_dir+fa_file, 'r')
    profile_list = np.loadtxt(fa_dir+"profile_list.txt")


    lats_list=[]
    lons_list=[]
    ST_list=[]
    Q2_list=[]
    T2_list=[]
    Vzonal10_list=[]
    Vmeridien10_list=[]

    data = []
    
    for k in range(len(profile_list)):
        xloc, yloc, fa_lat, fa_lon = profile_list[k]
        xloc, yloc = int(xloc), int(yloc)
        lats_list.append(fa_lat)
        lons_list.append(fa_lon)

        print(f"new point {fa_lat}, {fa_lon}")

        #SURFTEMPERATURE
        field = myfile.readfield(f"SURFTEMPERATURE")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        ST_list.append(floor[xloc, yloc])

        #CLSHUMI.SPECIFIQ
        field = myfile.readfield(f"CLSHUMI.SPECIFIQ")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        Q2_list.append(floor[xloc, yloc])

        #CLSTEMPERATURE
        field = myfile.readfield(f"CLSTEMPERATURE")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        T2_list.append(floor[xloc, yloc])

        #CLSVENT.MERIDIEN
        field = myfile.readfield(f"CLSVENT.MERIDIEN")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        Vmeridien10_list.append(floor[xloc, yloc])
        
        #CLSVENT.ZONAL
        field = myfile.readfield(f"CLSVENT.ZONAL")
        if field.spectral:
            field.sp2gp()
        floor = field.getdata()
        Vzonal10_list.append(floor[xloc, yloc])
    
    for k in range(len(lons_list)):
         data.append([lats_list[k], lons_list[k], ST_list[k], Q2_list[k], T2_list[k], Vzonal10_list[k], Vmeridien10_list[k]])
    df = pd.DataFrame(data, columns=["lat", "lon", "SURFTEMPERATURE", "CLSHUMI.SPECIFI", "CLSTEMPERATURE", "CLSVENT.ZONAL", "CLSVENT.MERIDIEN"])
    df.to_csv(fa_dir+"surface_fields.csv", index=False)
    print(f"stored in {fa_dir}")
    print(time.time() - start_time, "endddd")


def multiple_get_surfparams(month_list, day_list, reseau_list):
     for month in month_list:
        for day in day_list :
            for reseau in reseau_list:
                fa_dir = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{month:02}{day:02}T{reseau:02}00A/forecast/'
                get_surfparams(fa_dir, fa_file)


multiple_get_surfparams(d['month'], d['day'], d['time'])
