import numpy as np
import time

import plot_functions as pltf
from pyrttov_selected_points import run_Rttov


start = time.time()

myProfiles, iasiRttov, iasingRttov = run_Rttov()
#myProfiles_11, iasiRttov_11, iasingRttov_11 = run_Rttov(modifier_Q=1.1, layers=[850, 1050])
#myProfiles_1K, iasiRttov_1K, iasingRttov_1K = run_Rttov(modifier_T=1.0)


###### STATS
def stats(operation, variable) -> list:
    return [getattr(np, operation)([variable[j][k] for j in range(len(variable))]) for k in range(len(variable[0]))]

mean_P = stats("mean", myProfiles.P)
mean_T = stats("mean", myProfiles.T)
mean_Q = stats("mean", myProfiles.Q)
#mean_Q11 = stats("mean", myProfiles_11.Q)
mean_bt = stats("mean", iasiRttov.BtRefl)
#mean_bt11 = stats("mean", iasiRttov_11.BtRefl)
#mean_bt1K = stats("mean", iasiRttov_1K.BtRefl)
mean_btng = stats("mean", iasingRttov.BtRefl)
#mean_btng11 = stats("mean", iasingRttov_11.BtRefl)

std_T = stats("std", myProfiles.T)
std_Q = stats("std", myProfiles.Q)
std_bt = stats("std", iasiRttov.BtRefl)
std_btng = stats("std", iasingRttov.BtRefl)
#std_bt11 = stats("std", iasiRttov_11.BtRefl)
#std_bt1K = stats("std", iasiRttov_1K.BtRefl)

#differences_11 = np.subtract(iasiRttov_11.BtRefl, iasiRttov.BtRefl)
#differences_1K = np.subtract(iasiRttov_1K.BtRefl, iasiRttov.BtRefl)
#differencesng_11 = np.subtract(iasingRttov_11.BtRefl, iasingRttov.BtRefl)
#prou = stats("std", differences_11)
#prou3D = stats("std", differences_1K)
#proung = stats("std", differencesng_11)

#maxxes = sorted(prou, reverse=True)[:5]
#maxxesng = sorted(proung, reverse=True)[:5]
#indices = [prou.index(maxxes[k]) for k in range(len(maxxes))]
#indicesng = [proung.index(maxxesng[k]) for k in range(len(maxxesng))]
#print(indices)
#print("                  lol")
#print(indicesng)
###### PLOTS


pltf.plot_multiple_profiles(myProfiles.P, myProfiles.T, myProfiles.Q, mean_T, mean_Q, std_T, std_Q)
#pltf.plot_multiple_profiles([mean_P, mean_P], [mean_T, mean_T], [mean_Q, mean_Q11])
#pltf.plot_comparison(mean_bt, mean_bt11, "No Modif", "+10%", "Difference")
#pltf.plot_comparison(mean_bt, mean_bt1K, "No Modif", "+1K", "Difference")
#pltf.plot_specter(std_bt11, "Standard Deviation", [0, 8])
#pltf.plot_specter(std_bt1K, "Standard Deviation", [0, 8])
#pltf.plot_comparison(std_bt, std_bt11, "Std No Modif", "Std +10%", "Difference")
#pltf.plot_comparison(std_bt, std_bt1K, "Std No Modif", "Std +1K", "Difference")
#pltf.plot_specter(prou, "prout prout", [0, 0.5])
#pltf.plot_specter(proung, "prou3D", [0, 0.5])
#pltf.plot_specter_max(prou, "Std des différences (Std(+10% - No Modif))", [0., 0.6], indices, maxxes)
#pltf.plot_specter_max(proung, "Std des différences (Std(+10% - No Modif))", [0., 0.6], indicesng, maxxesng, iasing=True)
#pltf.plot_specter(prou3D, "Std des différences (Std(+1K - No Modif))", [0., 0.6])
pltf.plot_multiple_specters(mean_bt, mean_btng, std_bt, std_btng)


end = time.time()
print(f'time is {end-start} seconds')

    # ------------------------------------------------------------------------
    # Deallocate memory
    # ------------------------------------------------------------------------

    # Because of Python's garbage collector, there should be no need to
    # explicitly deallocate memory
