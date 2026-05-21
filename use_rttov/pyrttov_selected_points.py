
# Example of using the Rttov class to call RTTOV for multiple instruments
# with the emissivity and BRDF atlases

# Three Rttov instances are created representing three instruments
import time
import sys

import example_data as ex
import numpy as np
import pyrttov
import pandas as pd

from filter_points.select_zones import filter_latitudes
import plot_functions as pltf

start = time.time()


def get_selected_profiles(lats, lons, datestrings, parameter) -> np.ndarray:
    nprof = len(lats)
    outp = np.empty((nprof, 105))
    
    for i in range(nprof):
        lat, lon, datestring = lats[i], lons[i], datestrings[i]
        month, day, time = datestring[:2], datestring[2:4], datestring[4:]
        fa_dir = f"/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{month+day}T{time}00A/forecast/"
        df = pd.read_csv(fa_dir+"profile_PQT.csv")
        solo_df = df.loc[np.abs(df.lat-lat)<0.0001]
        profile = getattr(solo_df, parameter)
        profile_values = profile.values
        outp[i, :] = profile_values[:]
    return outp

def apply_surfaces(lats, lons, strdate, skin, s2m, modifier=1.0) -> np.ndarray:
    nprof = len(lats)
    
    for i in range(nprof):

        lat, lon, datestring = lats[i], lons[i], strdate[i]
        month, day, time = datestring[:2], datestring[2:4], datestring[4:]
        fa_dir = f"/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/2025{month+day}T{time}00A/forecast/"
        df = pd.read_csv(fa_dir+"surface_fields.csv")
        solo_df = df.loc[np.abs(df.lat-lat)<0.0001]
        surftemp = solo_df.SURFTEMPERATURE
        skin[i, 0] = surftemp.values[0]
        t2m = getattr(solo_df, "CLSTEMPERATURE")
        s2m[i, 1] = t2m.values[0]
        q2m = getattr(solo_df, "CLSHUMI.SPECIFI")
        s2m[i, 2] = q2m.values[0]*modifier
    return skin, s2m



### DIRECTORIES ###
rttov_installdir = '/cnrm/obs/data1/messagerj/rttov130'


profile_list = pd.read_csv("selection_coast.csv", dtype={'lat': np.float64, 'lon': np.float64, 'strdate': str})
filtered_list = filter_latitudes(profile_list, [0, 90])
lats = filtered_list.lat.values
lons = filtered_list.lon.values
strdate = filtered_list.strdate.values

allpression = get_selected_profiles(lats, lons, strdate, "pression")
allhumi = get_selected_profiles(lats, lons, strdate, "humidity")
alltemp = get_selected_profiles(lats, lons, strdate, "temperature")


def run_Rttov(modifier=1.0):

    # This example program simulates two profiles for each of three instruments
    # The example profile data are defined in example_data

    # ------------------------------------------------------------------------
    # Set up the profile data
    # ------------------------------------------------------------------------

    # Declare an instance of Profiles
    nlevels = len(allpression[0])-1
    nprofiles = len(filtered_list)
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
    myProfiles.P = allpression[:, 1:105]
    myProfiles.T = alltemp[:, 1:105]

    # Modify the temperature of the second profile
    #myProfiles.T[1, :] += 2
    myProfiles.Q = allhumi[:, 1:105]*10**6
    myProfiles.Q[:, :] *= modifier
    #myProfiles.Q[:, :] *= 1.1

    print(len(ex.ccco2_ex), nlevels)
    myProfiles.CO2 = expand2nprofiles(ex.ccco2_ex[1:], nprofiles)


    angles = np.array([[0.,  0., 45., 180.]], dtype=np.float64)
    s2m = np.array([[1013., 0.263178E+03, 0.950031E+04, 30., 30., 100000.]], dtype=np.float64)
    skin = np.array([[295., 35., 0., 0., 3.0, 5.0, 15.0, 0.1, 0.3]], dtype=np.float64)
    surftype = surftype = np.array([[0, 0]], dtype=np.int32)
    surfgeom = np.array([[10., 20., 0.]], dtype=np.float64)
    datetimes = np.array([[2015, 8, 1, 0, 0, 0]], dtype=np.int32)

    angles = np.tile(angles, (nprofiles, 1))
    s2m = np.tile(s2m, (nprofiles, 1))
    skin = np.tile(skin, (nprofiles, 1))
    surftype = np.tile(surftype, (nprofiles, 1))
    surfgeom = np.tile(surfgeom, (nprofiles, 1))
    datetimes = np.tile(datetimes, (nprofiles, 1))

    skin, s2m = apply_surfaces(lats, lons, strdate, skin, s2m, modifier=modifier)

    myProfiles.Angles = angles
    myProfiles.S2m = s2m
    myProfiles.Skin = skin
    myProfiles.SurfType = surftype
    myProfiles.SurfGeom = surfgeom
    myProfiles.DateTimes = datetimes



    # ------------------------------------------------------------------------
    # Set up Rttov instances for each instrument
    # ------------------------------------------------------------------------

    # Create three Rttov objects for three instruments
    iasiRttov = pyrttov.Rttov()

    # For HIRS and MHS we will read all channels, but we will read a subset
    # for SEVIRI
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
        iasiRttov.loadInst()#(chan_list_iasi)
    except pyrttov.RttovError as e:
        sys.stderr.write("Error loading instrument(s): {!s}".format(e))
        sys.exit(1)

    # Associate the profiles with each Rttov instance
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
        print("  Ch #{:02d} refl={:f}".format(nchan_iasi,
                                                  iasiRttov.BtRefl[p, nchan_iasi-1]))
        print()
    return myProfiles, iasiRttov
myProfiles, iasiRttov = run_Rttov(modifier=1.0)
myProfiles_11, iasiRttov_11 = run_Rttov(modifier=1.1)

mean_T = [np.mean([myProfiles.T[j][k] for j in range(len(myProfiles.T))]) for k in range(len(myProfiles.T[0]))]
mean_Q = [np.mean([myProfiles.Q[j][k] for j in range(len(myProfiles.Q))]) for k in range(len(myProfiles.Q[0]))]
mean_rad = [np.mean([iasiRttov.Rads[j][k] for j in range(len(iasiRttov.Rads))]) for k in range(len(iasiRttov.Rads[0]))]
mean_bt = [np.mean([iasiRttov.BtRefl[j][k] for j in range(len(iasiRttov.BtRefl))]) for k in range(len(iasiRttov.BtRefl[0]))]
mean_bt_11 = [np.mean([iasiRttov_11.BtRefl[j][k] for j in range(len(iasiRttov_11.BtRefl))]) for k in range(len(iasiRttov_11.BtRefl[0]))]

median_T = [np.median([myProfiles.T[j][k] for j in range(len(myProfiles.T))]) for k in range(len(myProfiles.T[0]))]
median_Q = [np.median([myProfiles.Q[j][k] for j in range(len(myProfiles.Q))]) for k in range(len(myProfiles.Q[0]))]

std_T = [np.std([myProfiles.T[j][k] for j in range(len(myProfiles.T))]) for k in range(len(myProfiles.T[0]))]
std_Q = [np.std([myProfiles.Q[j][k] for j in range(len(myProfiles.Q))]) for k in range(len(myProfiles.Q[0]))]
std_bt = [np.std([iasiRttov.BtRefl[j][k] for j in range(len(iasiRttov.BtRefl))]) for k in range(len(iasiRttov.BtRefl[0]))]

mean_P = [np.mean([myProfiles.P[j][k] for j in range(len(myProfiles.P))]) for k in range(len(myProfiles.P[0]))]
pltf.plot_exp(myProfiles.P[0], mean_T, mean_Q, mean_rad, mean_bt, std_Bt=[])
#pltf.plot_exp(myProfiles.P[0], myProfiles.T[0], myProfiles.Q[0], iasiRttov.Rads[0,:], iasiRttov.BtRefl[0,:])
pltf.plot_comparison(mean_bt, mean_bt_11, "No Modif", "Modif +10%")
#pltf.plot_selected_points(lats, lons, strdate)
#pltf.plot_multiple_profiles(myProfiles.P, myProfiles.T, myProfiles.Q, mean_T, mean_Q, std_T, std_Q, median_T, median_Q)
end = time.time()
print(f'time is {end-start} seconds')

    # ------------------------------------------------------------------------
    # Deallocate memory
    # ------------------------------------------------------------------------

    # Because of Python's garbage collector, there should be no need to
    # explicitly deallocate memory
