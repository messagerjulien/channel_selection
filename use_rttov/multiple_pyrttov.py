import time
import sys

import example_data as ex
import numpy as np
import pyrttov
import pandas as pd
import random
import json

import plot_functions as pltt

with open('configurations/config_odb.json') as f:
        d = json.load(f)
        print(d)

rttov_installdir = '/cnrm/obs/data1/messagerj/rttov130'
cwd = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']+d['day']}T{d['time']}00A/forecast/'

start = time.time()

fa_dir = f"/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']+d['day']}T{d['time']}00A/forecast/"

df = pd.read_csv(fa_dir+"profile_PQT.csv")
profile_list = np.loadtxt(fa_dir+"profile_list.txt")
#random_list = random.sample(list(profile_list), 6)
random_list = np.loadtxt(fa_dir+"random_list.txt")
random_list = np.array([random_list[0], random_list[0]])




if __name__ == '__main__':
    profile_stock = []
    for k in range(len(random_list)):
        solo_df = df.loc[np.abs(df.lat-random_list[k][2])<0.0001]
        Q_profile = solo_df.humidity.values
        T_profile = solo_df.temperature.values
        P_profile = solo_df.pression.values

        # This example program simulates two profiles for each of three instruments
        # The example profile data are defined in example_data

        # ------------------------------------------------------------------------
        # Set up the profile data
        # ------------------------------------------------------------------------

        # Declare an instance of Profiles
        nlevels = len(P_profile)-1
        nprofiles = 2
        myProfiles = pyrttov.Profiles(nprofiles, nlevels)


        def expand2nprofiles(n: int, nprof: int) -> np.ndarray:
                """Transform 1D array to a [nprof, nlevels] array"""
                outp = np.empty((nprof, len(n)), dtype=n.dtype)
                for i in range(nprof):
                        outp[i, :] = n[:]
                return outp

        myProfiles.GasUnits = 2 #ex.gas_units
        #myProfiles.P = expand2nprofiles(ex.p_ex, nprofiles)
        myProfiles.P = expand2nprofiles(P_profile[1:105], nprofiles)
        #myProfiles.T = expand2nprofiles(ex.t_ex, nprofiles)
        myProfiles.T = expand2nprofiles(T_profile[1:105], nprofiles)
        # Modify the temperature of the second profile
        myProfiles.T[1, :] += 2
        #myProfiles.Q = expand2nprofiles(ex.q_ex, nprofiles)
        myProfiles.Q = expand2nprofiles(Q_profile[1:105]*10**6, nprofiles)
        print(len(ex.ccco2_ex), nlevels)
        myProfiles.CO2 = expand2nprofiles(ex.ccco2_ex[1:105], nprofiles)

        myProfiles.Angles = ex.angles
        myProfiles.S2m = ex.s2m
        myProfiles.Skin = ex.skin
        myProfiles.SurfType = ex.surftype
        myProfiles.SurfGeom = ex.surfgeom
        myProfiles.DateTimes = ex.datetimes
        if k==1:
                myProfiles.Skin[0][0] = 270.
        # ------------------------------------------------------------------------
        # Set up Rttov instances for each instrument
        # ------------------------------------------------------------------------

        # Create three Rttov objects for the instrument
        iasiRttov = pyrttov.Rttov()

        nchan_iasi = 8461

        iasiRttov.FileCoef = '{}/{}'.format(rttov_installdir,
                                                "rtcoef_rttov13/rttov13pred101L/rtcoef_metop_2_iasi_o3co2.dat")
        iasiRttov.Options.AddInterp = True
        iasiRttov.Options.StoreTrans = True
        iasiRttov.Options.VerboseWrapper = True
        iasiRttov.Options.IrSeaEmisModel=1

        # Load the instruments: for HIRS and MHS do not supply a channel list and
        # so read all channels
        try:
                iasiRttov.loadInst()#(chan_list_iasi)
        except pyrttov.RttovError as e:
                sys.stderr.write("Error loading instrument(s): {!s}".format(e))
                sys.exit(1)

        # Associate the profiles with each Rttov instance
        iasiRttov.Profiles = myProfiles



        # Call the RTTOV direct model for each instrument:
        # no arguments are supplied to runDirect so all loaded channels are
        # simulated
        try:
                #hirsRttov.runDirect()
                iasiRttov.runDirect()
        except pyrttov.RttovError as e:
                sys.stderr.write("Error running RTTOV direct model: {!s}".format(e))
                sys.exit(1)

        # ------------------------------------------------------------------------
        # Print out some of the output
        # ------------------------------------------------------------------------

        print()
        print("SELECTED OUTPUT")
        print()


        print("IASI visible channel reflectances, channels 1-3")
        for p in range(nprofiles):
                print("Profile {:d}:".format(p))
                for c in range(nchan_iasi):
                        print("  Ch #{:02d} refl={:f}".format(c + 1,
                                                        iasiRttov.BtRefl[p, c]))
                print()

        profile_stock.append([myProfiles.P[0], myProfiles.T[0], myProfiles.Q[0], iasiRttov.Rads[0,:], iasiRttov.BtRefl[0,:]])

        end = time.time()
        print(f'time is {end-start} seconds')


    mean_T = [np.mean([profile_stock[j][1][k] for j in range(len(profile_stock))]) for k in range(len(profile_stock[0][1]))]
    mean_Q = [np.mean([profile_stock[j][2][k] for j in range(len(profile_stock))]) for k in range(len(profile_stock[0][1]))]
    mean_bt = [np.mean([profile_stock[j][4][k] for j in range(len(profile_stock))]) for k in range(len(profile_stock[0][3]))]

    std_T = [np.std([profile_stock[j][1][k] for j in range(len(profile_stock))]) for k in range(len(profile_stock[0][1]))]
    std_Q = [np.std([profile_stock[j][2][k] for j in range(len(profile_stock))]) for k in range(len(profile_stock[0][1]))]

    pltt.plot_comparison(profile_stock[0][4], profile_stock[1][4], "Tempe = 295", "Tempe = 270")
    #pltt.plot_map(random_list[:,2], random_list[:,3])
    #pltt.plot_multiple_profiles(profile_stock, mean_T, mean_Q, std_T, std_Q)
    #pltt.plot_multiple_specters(profile_stock, mean_bt)
        # ------------------------------------------------------------------------
        # Deallocate memory
        # ------------------------------------------------------------------------

        # Because of Python's garbage collector, there should be no need to
        # explicitly deallocate memory

