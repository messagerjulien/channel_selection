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

def get_a_band(dataframe, band):
    prouton = dataframe[band]
    dict_band = {k: v for k,v in zip(prouton.index.values, prouton.values) if v!= 0}
    return dict_band

band=900
type_of_selection = '_layered' if params.by_layers else ''
namefile_band= f"count_{params.instrument}_{params.peak}_band_{band}_{params.order[0][0]+params.order[1][0]}"
namefile= f"count_{params.instrument}_{params.peak}_{params.band}_{params.number_channels}_{params.order[0][0]+params.order[1][0]}"
df_full=pd.read_parquet(f'storage/chan_selection_outputs/{namefile}.parquet')


dict_bandest = get_a_band(df_full, band)

big_df.weight_norm_value
big_df = big_df.loc[big_df.chan_num.isin(list(dict_bandest.keys()))]
mean_weight_func = {}
P_profile = np.mean(big_df.p_prof)
for k in list(dict_bandest.keys()):
    mean_weight_func[k] = (np.mean(big_df.weight_norm_value.loc[big_df.chan_num==k]))


plot_combined_histogram(df_mean.values, dict_bandest, namefile_band, P_profile, mean_weight_func, chan_min, chan_max)