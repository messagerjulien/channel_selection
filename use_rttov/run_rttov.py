import numpy as np
import time
import pandas as pd

import plot_functions as pltf
from pyrttov_selected_points import run_Rttov
from profiles101std import standard101lev_allgas as std101

start = time.time()

run_11 = True
run_1K = True

myProfiles, iasiRttov, iasingRttov = run_Rttov()
if run_11:
    myProfiles_11, iasiRttov_11, iasingRttov_11 = run_Rttov(modifier_Q=1.1, layers=[0, 1050])
if run_1K :
    myProfiles_1K, iasiRttov_1K, iasingRttov_1K = run_Rttov(modifier_T=1.0)

mean_tauLevels = np.mean(iasiRttov.TauLevels, axis=0)

def weight_plot_equation(
        _n_levels: int = None,
        _rttov_tau_lvls: np.array = None, 
        _p_profile: np.array = None
) -> float:
    """
    Equation for the calculation of the weight plot function. As found in the initial commit for
    script compute_weight_funcs_aws.py

    Parameters
    ----------
    _n_levels : json
        The total number of vertical levels.
    _rttov_tau_lvls : np.array
        The rttov coefficients for each vertical atmospheric level.
    _p_profile : np.array
        The atmospheric pressure profile.
    
    Returns
    ----------
    float
        The weight value.
    """
    y = (_rttov_tau_lvls[1:_n_levels]-_rttov_tau_lvls[0:_n_levels-1]) / \
        (np.log(abs((_p_profile[0:_n_levels-1]*100)-np.log(_p_profile[1:_n_levels]*100))))
    
    return y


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




weight_function = np.empty((8461, 103))
for k in range(len(mean_tauLevels)):
    weight_function[k] = weight_plot_equation(104, np.array(mean_P), np.array(mean_tauLevels[k]))
    #weight_function[k] = weight_plot_equation(101, std101['US76 STANDARD']['P'], np.array(mean_tauLevels[k][:101]))

maxxes_wf = [np.max(weight_function[k]) for k in range(len(weight_function))]
peak_wf = [weight_function[k].tolist().index(maxxes_wf[k])+1 for k in range(len(maxxes_wf))]
peak_pressure_wf = np.array(mean_P)[peak_wf]

dataframe_3bands = pd.DataFrame(data={"peak_wf":peak_pressure_wf,
                               "Humi":np.mean(differences_11, axis=0),
                               "Temp":np.mean(differences_1K, axis=0)})
dataframe_band2 = dataframe_3bands.loc[(dataframe_3bands.index>=2261)&(dataframe_3bands.index<=5421)]


layers=[1050, 900, 800, 700, 600, 500, 400, 300, 200, 100, 0]

for k in range(len(layers)-1):
    dataframe_layer = dataframe_band2.loc[(dataframe_band2.peak_wf>layers[k+1])&(dataframe_band2.peak_wf<layers[k])]
    selected_max_humi = dataframe_layer.nsmallest(10, ['Humi'])
    selected_min_temp = selected_max_humi.nlargest(3, ['Temp'])






###### PLOTS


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
