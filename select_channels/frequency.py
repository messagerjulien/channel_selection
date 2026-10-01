import os
import sys
import getopt
import pandas as pd
import numpy as np

from reader import Parameters

# Extracting launch params :
input_file_path = sys.argv[2] 
params = Parameters(input_file_path)

layers=params.layers
peak = params.peak

if params.instrument == 'iasi_ng':
    df = pd.read_parquet('storage/delta_profiles_ng.parquet')
    big_df = pd.read_parquet("/cnrm/obs/data1/messagerj/play_rttov/storage/rttov_data_pool/df_iasing_rttov_data.parquet")
    chan_min = 2261*2-1
    chan_max = 5421*2-1
elif params.instrument == 'iasi':
    df = pd.read_parquet('storage/delta_profiles.parquet')
    big_df = pd.read_parquet("/cnrm/obs/data1/messagerj/play_rttov/storage/rttov_data_pool/df_iasi_rttov_data.parquet")
    chan_min = 2261
    chan_max = 5421

if params.band == 'both':
    pass
elif params.band == 'left':
    chan_max = chan_max-(chan_max-chan_min)//2
elif params.band == 'right':
    chan_min = chan_max-(chan_max-chan_min)//2

profile_list = df.profile_type.unique()
big_df = big_df.loc[(big_df.chan_num>=chan_min)&(big_df.chan_num<=chan_max)]
counter = [[0 for _ in range(len(layers)-1)] for _ in range(chan_min, chan_max+1)]


for k in range(len(layers)-1):
    for profile in profile_list :
        deltas = df.loc[(df.profile_type==profile)]
        dataframe_profile = big_df.loc[big_df.profile_type==profile]
        if peak=='pressure_peak' :
            dataframe_layer = dataframe_profile.loc[(dataframe_profile[peak]>layers[k+1])&(dataframe_profile[peak]<layers[k])]
        elif peak=='jacobian_peak' :
            jacobian_peak = {ind : dataframe_profile.p_prof[dataframe_profile.chan_num==ind].values[0][np.argmax(abs(dataframe_profile.q_jacob_scaled_per_chan[dataframe_profile.chan_num==ind]).values[0])] for ind in dataframe_profile.chan_num.values}
            dataframe_layer = dataframe_profile.loc[dataframe_profile.chan_num.isin([jp for jp in jacobian_peak.keys() if ((jacobian_peak[jp]>layers[k+1])&(jacobian_peak[jp]<layers[k]))])]
        layered = dataframe_layer.chan_num.values
        deltas = deltas.loc[deltas.chan_num.isin(layered)]
        try :
            selected_max_humi = deltas.nsmallest(10, params.order[0])
        except IndexError :
            selected_max_humi = deltas
        try:
            selected_min_temp = selected_max_humi.nsmallest(3, params.order[1])
        except IndexError :
            selected_min_temp = selected_max_humi
        for j in selected_min_temp.chan_num.values:
            counter[j-chan_min][k]+=1
        print(f'profile {profile} done')
    df_count= pd.DataFrame(data = counter, columns=layers[1:], index=range(chan_min, chan_max+1))
    df_count.to_parquet(f'storage/chan_selection_outputs/count_{params.instrument}_{peak}_{params.band}_{params.number_channels}_{params.order[0][0]+params.order[1][0]}.parquet')
        
        