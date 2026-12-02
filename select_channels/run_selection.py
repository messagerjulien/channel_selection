import sys
import pandas as pd
import numpy as np
from reader import Parameters
from plot_functions import plot_largest_channels, plot_combined_histogram

# Extracting launch params :
input_file_path = "configurations/channel_selection.yaml"
#input_file_path = sys.argv[2] 
params = Parameters(input_file_path)

if params.instrument == 'iasi_ng':
    df_mean = pd.read_parquet('storage/mean_specters_ng.parquet')
    big_df = pd.read_parquet("/cnrm/obs/data1/messagerj/play_rttov/storage/rttov_data_pool/df_iasing_rttov_data.parquet")
    chan_min = 2261*2-1
    chan_max = 5421*2-1
elif params.instrument == 'iasi':
    df_mean = pd.read_parquet('storage/mean_specters.parquet')
    big_df = pd.read_parquet("/cnrm/obs/data1/messagerj/play_rttov/storage/rttov_data_pool/df_iasi_rttov_data.parquet")
    chan_min = 2261
    chan_max = 5421

if params.band == 'both':
    pass
elif params.band == 'left':
    chan_max = chan_max-(chan_max-chan_min)//2
elif params.band == 'right':
    chan_min = chan_max-(chan_max-chan_min)//2

#def get_largest_channels(dataframe, number=30):
#    total = dataframe.sum(axis=1).nlargest(n=number)
#    dict_largest = {k: v for k, v in zip(total.index.values, total.values)}
#    return dict_largest

def get_largest_channels(dataframe, number=30):
    total = dataframe.sum(axis=1).nlargest(n=number)
    dict_largest = {}
    for channel in total.index :
        dict_largest[channel] = dataframe.loc[channel]
    return dict_largest

def get_largest_by_band(dataframe, number=30):
    dict_largest = {}
    for column in params.layers[1:] :
        prouton = dataframe.nlargest(n=number, columns=[column])
        i=0
        objectif=0
        while objectif!=3 :
            if prouton.index.values[i] in list(dict_largest.keys()):
                i+=1
            elif prouton.index.values[i] not in list(dict_largest.keys()):
                dict_largest[prouton.index.values[i]] = prouton.loc[prouton.index[i]]
                i+=1
                objectif+=1
        
    return dict_largest


type_of_selection = '_layered' if params.by_layers else ''
namefile= f"count_{params.instrument}_{params.peak}_{params.band}_{params.number_channels}_{params.order[0][0]+params.order[1][0]}"
df_full=pd.read_parquet(f'storage/chan_selection_outputs/{namefile}.parquet')


if params.by_layers :
    dict_largest = get_largest_by_band(df_full)
else :
    dict_largest = get_largest_channels(df_full)


big_df.weight_norm_value
big_df = big_df.loc[big_df.chan_num.isin(list(dict_largest.keys()))]
P_profile = np.mean(big_df.p_prof)

if params.peak == 'pressure_peak':
    mean_weight_func = {}
    for k in list(dict_largest.keys()):
        mean_weight_func[k] = (np.mean(big_df.weight_norm_value.loc[big_df.chan_num==k]))
        mean_weight_func[k] = mean_weight_func[k]/np.max(mean_weight_func[k])
elif params.peak == 'jacobian_peak':
    mean_jacobian = {}
    for k in list(dict_largest.keys()):
        mean_jacobian[k] = (np.mean(big_df.q_jacob_scaled_per_chan.loc[big_df.chan_num==k]))
        mean_jacobian[k] = mean_jacobian[k][1:-1]/np.max(np.abs(mean_jacobian[k]))
    mean_weight_func = mean_jacobian
    type_of_selection += '_test'


with open('/cnrm/obs/data1/messagerj/iasi_channels_314', 'r') as file:
    data = file.read()

d = eval(data)
compteur_314 = 0
for k in list(dict_largest.keys()):
    if str(k) in d.keys():
        print(f'the channel corresponding is {k}')
        compteur_314 += 1
print(f'LE NOMBRE DE MACHIN MACHIN EST {compteur_314} .........................')



#plot_largest_channels(dict_largest)
chan_min = 2261
chan_max = 5421
plot_combined_histogram(df_mean.values, dict_largest, namefile+type_of_selection, P_profile, mean_weight_func, chan_min, chan_max)