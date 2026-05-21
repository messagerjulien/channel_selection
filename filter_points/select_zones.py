import pandas as pd
import numpy as np
import plot_functions as pltf


def filter_latitudes(profile_list, latitudes, symmetry=True):
    lat_min = min(latitudes)
    lat_max = max(latitudes)
    filtered_list_a = profile_list.loc[profile_list.lat > lat_min]
    filtered_list_a = filtered_list_a.loc[profile_list.lat < lat_max]
    if symmetry :
        filtered_list_b = profile_list.loc[profile_list.lat > -lat_max]
        filtered_list_b = filtered_list_b.loc[profile_list.lat < -lat_min]
        filtered_list = pd.concat([filtered_list_a, filtered_list_b])
    else :
        filtered_list = filtered_list_a

    return filtered_list
