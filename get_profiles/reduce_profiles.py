from matplotlib import pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch

import geopandas as gpd
import cartagen as c4
from shapely import Point

import pandas as pd
import json
import numpy as np
import cartopy.crs as ccrs

import plot_functions as pltt


with open('configurations/config_profile.json') as f:
        d = json.load(f)
        print(d)


#fa_dir = f"/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']+d['day']}T{d['time']}00A/forecast/"
#df = pd.read_csv(fa_dir+"profile_PQT.csv")
#profile_list = np.loadtxt(fa_dir+"profile_list.txt")


def point_reduction(profile_list, k_means=False, label_grid=True):
    coordinates = profile_list[:,2:4]
    points = [ Point(*coord) for coord in coordinates ]
    gdf = gpd.GeoDataFrame([ {'geometry': points[i]} for i in range(0, len(points)) ])
    #gdf = gpd.GeoDataFrame([ {'value': values[i], 'geometry': points[i]} for i in range(0, len(points)) ])

    if k_means :
        ratio = 0.1
        k_means = c4.kmeans_simplification(gdf, ratio)
        profile_list = np.array([list(profile_list[k]) for k in range(len(profile_list)) if k_means['selected_kmeans'][k]])
        coordinates = profile_list[:,2:4]
        points = [ Point(*coord) for coord in coordinates ]
        gdf = gpd.GeoDataFrame([ {'geometry': points[i]} for i in range(0, len(points)) ])

    if label_grid :
        label_grid, _ = c4.labelgrid_simplification(gdf, 40, 40, 'square', grid=True)
        profile_list = np.array([list(profile_list[k]) for k in range(len(profile_list)) if label_grid['selected_labelgrid'][k]])
        coordinates = profile_list[:,2:4]
    
    reduced_points = coordinates
    return reduced_points

def multiple_point_reduction(months, days, time):
    reduced_points = []
    for month in months:
        for day in days:
            for reseau in time:
                fa_dir = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{month:02}{day:02}T{reseau:02}00A/forecast/'
                profile_list = np.loadtxt(fa_dir+"profile_list.txt")
                points_remaning = point_reduction(profile_list)
                points_remaning = points_remaning.tolist()
                for k in range(len(points_remaning)):
                     points_remaning[k].append(f'{month:02}{day:02}{reseau:02}')
                print(points_remaning, "nb of points remaining :", len(points_remaning))
                reduced_points.extend(points_remaning)
    print(reduced_points, len(reduced_points))
    return reduced_points
                    
reduced_points = multiple_point_reduction(d['month'], d['day'], d['time'])
lats, lons, strdate = zip(*reduced_points)
df = pd.DataFrame(reduced_points, columns=["lat", "lon", "strdate"])
df.to_csv("selection_alldate.csv", index=False)

pltt.plot_selected_points(lats, lons, strdate)
