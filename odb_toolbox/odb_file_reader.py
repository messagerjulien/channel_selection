##### EXPLOITATION DES FICHIERS ECMA ET CCMA #####

import xarray as xr
import json
from plot_functions import plot_map



def profile_listing():
    
    
    with open('configurations/config_odb.json') as f:
        d = json.load(f)
        print(d)

    block = d['block']
    month = d['month']
    day = d['day']
    time = d['time']
    channel = d['channel']
    parameter = d['parameter']
    condition = d['conditions']   
    
    screening_dir = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{month:02}{day:02}T{time:02}00A/screening/ecma-iasi/'

    filename = f'iasi_2025{month:02}{day:02}{time:02}_{block[0]}.nc'

    #process du fichier :
    dataset = xr.open_dataset(screening_dir+filename)

    var_dict = {}
    for variable in dataset.variables.keys():
        endString = dataset[variable].odb_name.index('@')
        var_name = dataset[variable].odb_name[:endString]
        var_dict[var_name] = variable



    print(f'File successfully opened')
    print(" ")
    print("################################################################################")
    print(" ")
    selected_data = get_from_conditions(dataset, channel, condition, var_dict) 

    lat = getattr(selected_data, var_dict['lat'])
    lon = getattr(selected_data, var_dict['lon'])
    print(f"Number of obs remaining : {len(lat)}")
    #plot_map(lat, lon, getattr(selected_data, var_dict[parameter]))
    return lat, lon



def get_from_conditions(dataset, channel, condition, var_dict):
    dataset_1194 = dataset.where(getattr(dataset, var_dict['vertco_reference_1'])==1194, drop=True)
    dataset = dataset.where(getattr(dataset, var_dict['vertco_reference_1'])==channel, drop=True)
    if condition["cld_contam"]:
        dataset = dataset.where(getattr(dataset_1194, var_dict['datum_event1.contam_cld_flag'])==0, drop=True)
    if condition["lsm"]:
        dataset = dataset.where(getattr(dataset, var_dict['lsm'])==0.0, drop=True)
    if condition["tsfc"]:
        dataset =  dataset.where(getattr(dataset, var_dict['tsfc'])>273.15, drop=True)
    if condition["cld_cover"]:
        dataset = dataset.where(getattr(dataset, var_dict['cldcover'])==0.0, drop=True)
    if condition["zenith"]:
        dataset =  dataset.where(getattr(dataset, var_dict['zenith'])<2.8, drop=True)
    return dataset

    conditions={
        "all": "",
        "lsm": "lsm=0.0",
        "tsfc": "tsfc>273.15",
        "cld": "datum_event1.contam_cld_flag==0",
        "zenith": "zenith between 0 and 28",
        "g": "(zenith between 0 and 28) and tsfc > 273.15 and lsm=0.0 and datum_event1.contam_cld_flag==0"
    }

#lat, lon = profile_listing()
#plot_map(lat, lon, getattr(selected_data, var_dict[parameter]))
