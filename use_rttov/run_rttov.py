import os
import numpy as np
import time
import pandas as pd

import plot_functions as pltf
from pyrttov_selected_points import run_Rttov
from profiles101std import standard101lev_allgas as std101

start = time.time()
df = pd.read_parquet("/cnrm/obs/data1/messagerj/play_rttov/storage/rttov_data_pool/df_iasi_rttov_data.parquet")
list_profiles = df.profile_type.unique()

layers=[1050, 900, 800, 700, 600, 500, 400, 300, 200, 100, 0]

if not os.path.exists('storage/delta_profiles.parquet'):
    df_full=pd.DataFrame(columns=["profile_type", "chan_num", "humi", "temp"])
else :
    df_full=pd.read_parquet('storage/delta_profiles.parquet')
id_profile=[]
layer_name=[]
channels_selected=[]
peak_wf=[]
humi=[]
temp=[]


for k in range(len(list_profiles)):
    selected_data=list_profiles[k]
    if selected_data=='06m32m024':
        pass
    else :
        current_df = df[df.profile_type==selected_data]
        
        run_11 = True
        run_1K = True

        myProfiles, iasiRttov, iasingRttov = run_Rttov(selected_data=selected_data)
        if run_11:
            myProfiles_11, iasiRttov_11, iasingRttov_11 = run_Rttov(selected_data=selected_data, modifier_Q=1.1)
        if run_1K :
            myProfiles_1K, iasiRttov_1K, iasingRttov_1K = run_Rttov(selected_data=selected_data, modifier_T=1.0)







        ###### STATS
        def stats(operation, variable) -> list:
            return [getattr(np, operation)([variable[j][k] for j in range(len(variable))]) for k in range(len(variable[0]))]

        mean_P = stats("mean", myProfiles.P)
        mean_T = stats("mean", myProfiles.T)
        mean_Q = stats("mean", myProfiles.Q)
        mean_bt = stats("mean", iasiRttov.BtRefl)
        mean_btng = stats("mean", iasingRttov.BtRefl)

        std_T = stats("std", myProfiles.T)
        std_Q = stats("std", myProfiles.Q)
        std_bt = stats("std", iasiRttov.BtRefl)
        std_btng = stats("std", iasingRttov.BtRefl)

        if run_11 :
            mean_Q11 = stats("mean", myProfiles_11.Q)
            mean_bt11 = stats("mean", iasiRttov_11.BtRefl)
            mean_btng11 = stats("mean", iasingRttov_11.BtRefl)
            std_bt11 = stats("std", iasiRttov_11.BtRefl)
            differences_11 = np.subtract(iasiRttov_11.BtRefl, iasiRttov.BtRefl)
            differencesng_11 = np.subtract(iasingRttov_11.BtRefl, iasingRttov.BtRefl)
            mean_diff_11 = [mean_bt11[k] - mean_bt[k] for k in range(len(mean_bt))]


        if run_1K :
            mean_bt1K = stats("mean", iasiRttov_1K.BtRefl)
            std_bt1K = stats("std", iasiRttov_1K.BtRefl)
            differences_1K = np.subtract(iasiRttov_1K.BtRefl, iasiRttov.BtRefl)
            mean_diff_1K = [mean_bt1K[k] - mean_bt[k] for k in range(len(mean_bt))]



        dataframe_3bands = pd.DataFrame(data={"profile_type":current_df.profile_type,
                                            "chan_num":current_df.chan_num,
                                    "humi":np.mean(differences_11, axis=0),
                                    "temp":np.mean(differences_1K, axis=0)})
        df_full = pd.concat([df_full, dataframe_3bands])
        print(f'{k} done')
df_full.to_parquet('storage/delta_profiles.parquet')

"""dataframe_band2 = dataframe_3bands.loc[(dataframe_3bands.chan_num>=2261)&(dataframe_3bands.chan_num<=5421)]



    for k in range(len(layers)-1):
        dataframe_layer = dataframe_band2.loc[(dataframe_band2.peak_wf>layers[k+1])&(dataframe_band2.peak_wf<layers[k])]
        try :
            selected_max_humi = dataframe_layer.nsmallest(10, ['Temp'])
        except IndexError :
            selected_max_humi = dataframe_layer
        try:
            selected_min_temp = selected_max_humi.nsmallest(3, ['Humi'])
        except IndexError :
            selected_min_temp = selected_max_humi
        for j in range(min(len(selected_min_temp), 3)):
            id_profile.append(selected_data)
            layer_name.append(f"{layers[k+1]}_{layers[k]}")
            channels_selected.append(selected_min_temp.chan_num[selected_min_temp.index[j]])
            peak_wf.append(selected_min_temp.peak_wf[selected_min_temp.index[j]])
            humi.append(selected_min_temp.Humi[selected_min_temp.index[j]])
            temp.append(selected_min_temp.Temp[selected_min_temp.index[j]])
        print(selected_min_temp)
        df_wf = df.weight_norm_value.loc[channels_selected]
prouton = pd.DataFrame(data = {"profile_id": id_profile,
                                "layer": layer_name,
                                "chan_num": channels_selected,
                                "pressure_peak": peak_wf,
                                "humi": humi,
                                "temp": temp
})
prouton.to_csv("storage/chan_selection_outputs/selection_minmax_10lay_3chan.csv")"""

print("done asf")
print(f"done in {time.time() - start} seconds")
    






###### PLOTS

#pltf.plot_specter_max(mean_bt, "Mean of brightness temperature", [200, 300], channels_selected, channels_selected)
#pltf.plot_weight_functions(df.p_prof[:1], df_wf.values)
#pltf.plot_multiple_profiles(myProfiles.P, myProfiles.T, myProfiles.Q, mean_T, mean_Q, std_T, std_Q)
#pltf.plot_multiple_profiles([mean_P, mean_P], [mean_T, mean_T], [mean_Q, mean_Q11])
#pltf.plot_comparison(mean_bt, mean_bt11, "No Modif", "+10%", "Difference")
#pltf.plot_comparison(mean_bt, mean_bt1K, "No Modif", "+1K", "Difference")
#pltf.plot_specter(std_bt11, "Standard Deviation", [0, 8])
#pltf.plot_specter(std_bt1K, "Standard Deviation", [0, 8])
#pltf.plot_comparison(std_bt, std_bt11, "Std No Modif", "Std +10%", "Difference")
#pltf.plot_comparison(std_bt, std_bt1K, "Std No Modif", "Std +1K", "Difference")
#pltf.plot_specter(prou, "prout prout", [0, 0.5])
#pltf.plot_specter(proung, "prou3D", [0, 0.5])
#pltf.plot_specter_max(mean_diff_11, "Mean of brightness temperature (+10% - No Modif)", [0., -1.], indices_1K, maxxes_1K)
#pltf.plot_specter_max(proung, "Std des différences (Std(+10% - No Modif))", [0., 0.6], indicesng, maxxesng, iasing=True)
#pltf.plot_specter(prou3D, "Std des différences (Std(+1K - No Modif))", [0., 0.6])
#pltf.plot_multiple_specters(mean_bt, mean_btng, std_bt, std_btng)


end = time.time()
print(f'time is {end-start} seconds')
