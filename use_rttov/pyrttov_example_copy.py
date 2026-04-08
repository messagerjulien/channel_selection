
# Example of using the Rttov class to call RTTOV for multiple instruments
# with the emissivity and BRDF atlases

# Three Rttov instances are created representing three instruments
import time
import sys

import example_data as ex
import numpy as np
import pyrttov
import pandas as pd
import random
import json

#import get_profiles.test_epygram
import plot_functions as pltt

with open('odb_toolbox/config_odb.json') as f:
        d = json.load(f)
        print(d)

rttov_installdir = '/cnrm/obs/data1/messagerj/rttov130'
cwd = f'/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']+d['day']}T{d['time']}00A/forecast/'
humi = "profile_indian_HUMI.SPECIFI.txt"
temperature = "profile_indian_TEMPERATURE.txt"
pression = "profile_indian_PRESSION.txt"

start = time.time()

fa_dir = f"/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{d['month']+d['day']}T{d['time']}00A/forecast/"

df = pd.read_csv(fa_dir+"profile_PQT.csv")
profile_list = np.loadtxt(fa_dir+"profile_list.txt")
#df = pd.read_csv("out.csv")
random_profiles = random.sample(list(profile_list), 10)
random_profile = random.sample(list(profile_list), 1)
solo_df = df.loc[df.lat==random_profile[0][2]]
Q_profile = solo_df.humidity.values
T_profile = solo_df.temperature.values
P_profile = solo_df.pression.values


if __name__ == '__main__':

    # This example program simulates two profiles for each of three instruments
    # The example profile data are defined in example_data

    # ------------------------------------------------------------------------
    # Set up the profile data
    # ------------------------------------------------------------------------

    # Declare an instance of Profiles
    nlevels = len(P_profile[4:105])
    nprofiles = 2
    myProfiles = pyrttov.Profiles(nprofiles, nlevels)
#    myProfiles = 1


    # Associate the profiles and other data from example_data.h with myProfiles
    # Note that the simplecloud, clwscheme, icecloud and zeeman data are not mandatory and
    # are omitted here

    def expand2nprofiles(n: int, nprof: int) -> np.ndarray:
        """Transform 1D array to a [nprof, nlevels] array"""
        outp = np.empty((nprof, len(n)), dtype=n.dtype)
        for i in range(nprof):
            outp[i, :] = n[:]
        return outp

    myProfiles.GasUnits = 2 #ex.gas_units
    #myProfiles.P = expand2nprofiles(ex.p_ex, nprofiles)
    myProfiles.P = expand2nprofiles(P_profile[4:105], nprofiles)
    #myProfiles.T = expand2nprofiles(ex.t_ex, nprofiles)
    myProfiles.T = expand2nprofiles(T_profile[4:105], nprofiles)
    # Modify the temperature of the second profile
    myProfiles.T[1, :] += 2
    #myProfiles.Q = expand2nprofiles(ex.q_ex, nprofiles)
    myProfiles.Q = expand2nprofiles(Q_profile[4:105]*10**6, nprofiles)
    myProfiles.CO2 = expand2nprofiles(ex.co2_ex, nprofiles)

    myProfiles.Angles = ex.angles
    myProfiles.S2m = ex.s2m
    myProfiles.Skin = ex.skin
    myProfiles.SurfType = ex.surftype
    myProfiles.SurfGeom = ex.surfgeom
    myProfiles.DateTimes = ex.datetimes

    # ------------------------------------------------------------------------
    # Set up Rttov instances for each instrument
    # ------------------------------------------------------------------------

    # Create three Rttov objects for three instruments
    #hirsRttov = pyrttov.Rttov()
    iasiRttov = pyrttov.Rttov()

    # For HIRS and MHS we will read all channels, but we will read a subset
    # for SEVIRI
    #nchan_hirs = 19
    nchan_iasi = 8461

    # For SEVIRI exclude ozone and hi-res vis channels (9 and 12) in this
    # example
    #chan_list_iasi = (1191, 1194)#, 1271, 2701)

    # Set the options for each Rttov instance:
    # - the path to the coefficient file must always be specified
    # - turn RTTOV interpolation on (because input pressure levels differ from
    #   coefficient file levels)
    # - set the verbose_wrapper flag to true so the wrapper provides more
    #   information
    # - enable solar simulations for SEVIRI
    # - enable CO2 simulations for HIRS (the CO2 profiles are ignored for
    #   the SEVIRI and MHS simulations)
    # - enable the store_trans wrapper option for MHS to provide access to
    #   RTTOV transmission structure



    #hirsRttov.FileCoef = '{}/{}'.format(rttov_installdir,
    #                                   "rtcoef_rttov13/rttov13pred54L/rtcoef_metop_1_hirs_o3co2.dat")
    #hirsRttov.Options.AddInterp = True
    #hirsRttov.Options.CO2Data = True
    #hirsRttov.Options.VerboseWrapper = True

    iasiRttov.FileCoef = '{}/{}'.format(rttov_installdir,
                                          "rtcoef_rttov13/rttov13pred101L/rtcoef_metop_2_iasi_o3co2.dat")
    iasiRttov.Options.AddInterp = True
    iasiRttov.Options.StoreTrans = True
    iasiRttov.Options.VerboseWrapper = True
    iasiRttov.Options.IrSeaEmisModel=1

    # Load the instruments: for HIRS and MHS do not supply a channel list and
    # so read all channels
    try:
        #hirsRttov.loadInst()
        iasiRttov.loadInst()#(chan_list_iasi)
    except pyrttov.RttovError as e:
        sys.stderr.write("Error loading instrument(s): {!s}".format(e))
        sys.exit(1)

    # Associate the profiles with each Rttov instance
    #hirsRttov.Profiles = myProfiles
    iasiRttov.Profiles = myProfiles


    # ------------------------------------------------------------------------
    # Load the emissivity and BRDF atlases
    # ------------------------------------------------------------------------

    # Load the emissivity and BRDF atlases:
    # - load data for the month in the profile data
    # - load the IR emissivity atlas data for multiple instruments so it can be used for SEVIRI and HIRS
    # - SEVIRI is the only VIS/NIR instrument we can use the single-instrument initialisation for the BRDF atlas
    """
    irAtlas = pyrttov.Atlas()
    irAtlas.AtlasPath = '{}/{}'.format(rttov_installdir, "emis_data")
    irAtlas.loadIrEmisAtlas(ex.datetimes[0][1], ang_corr=True) # Include angular correction, but do not initialise for single-instrument                               # Do not use BRDF atlas for sea surface types

    # TELSEM2 atlas does not require an Rttov object to initialise
    mwAtlas = pyrttov.Atlas()
    mwAtlas.AtlasPath = '{}/{}'.format(rttov_installdir, "emis_data")
    mwAtlas.loadMwEmisAtlas(ex.datetimes[0][1])

    # Set up the surface emissivity/reflectance arrays and associate with the Rttov objects
    #surfemisrefl_hirs = np.zeros((5,nprofiles,nchan_hirs), dtype=np.float64)
    surfemisrefl_iasi = np.zeros((5,nprofiles,nchan_iasi), dtype=np.float64)



    #hirsRttov.SurfEmisRefl = surfemisrefl_hirs
    iasiRttov.SurfEmisRefl = surfemisrefl_iasi
    
    # ------------------------------------------------------------------------
    # Call RTTOV
    # ------------------------------------------------------------------------

    # Surface emissivity/reflectance arrays must be initialised *before every call to RTTOV*
    # Negative values will cause RTTOV to supply emissivity/BRDF values (i.e. equivalent to
    # calcemis/calcrefl TRUE - see RTTOV user guide)

    #surfemisrefl_hirs[:,:,:]   = -1.
    surfemisrefl_iasi[:,:,:]    = -1.
   

    # Call emissivity and BRDF atlases
    try:
        # Do not supply a channel list for SEVIRI: this returns emissivity/BRDF values for all
        # *loaded* channels which is what is required
        #surfemisrefl_hirs[0,:,:] = irAtlas.getEmisBrdf(hirsRttov)
        surfemisrefl_iasi[0,:,:] = irAtlas.getEmisBrdf(iasiRttov)

    except pyrttov.RttovError as e:
        # If there was an error the emissivities/BRDFs will not have been modified so it
        # is OK to continue and call RTTOV with calcemis/calcrefl set to TRUE everywhere
        sys.stderr.write("Error calling atlas: {!s}".format(e))
    """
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


    #print("HIRS radiances")
    #for p in range(nprofiles):
    #    print("Profile {:d}:".format(p))
    #    for c in range(nchan_hirs):
    #        print("  Ch #{:02d} rad={:f}".format(c + 1, hirsRttov.Rads[p, c]))
    #    print()


    print("IASI visible channel reflectances, channels 1-3")
    for p in range(nprofiles):
        print("Profile {:d}:".format(p))
        for c in range(nchan_iasi):
            print("  Ch #{:02d} refl={:f}".format(c + 1,
                                                  iasiRttov.BtRefl[p, c]))
        print()

pltt.plot_exp(myProfiles.P[0], myProfiles.T[0], myProfiles.Q[0], iasiRttov.Rads[0,:], iasiRttov.BtRefl[0,:])

end = time.time()
print(f'time is {end-start} seconds')

    # ------------------------------------------------------------------------
    # Deallocate memory
    # ------------------------------------------------------------------------

    # Because of Python's garbage collector, there should be no need to
    # explicitly deallocate memory
