##### EXPLOITATION DES FICHIERS LEVEL 1C #####

import netCDF4
import matplotlib.pyplot as plt
cwd = '/cnrm/obs/data1/messagerj/metop_sample/metop_sample'
file2read = netCDF4.Dataset(cwd+'/IASIL1_20250628T233854Z_20250629T012053Z_epct_9a1fca36_F.nc','r')

print(file2read.variables.keys())
temp = file2read.variables['gs_1c_spect']
lons = file2read.variables['lon']
lats = file2read.variables['lat']

data = temp[:]*1

#plt.contourf(data[:, :, 1])
cropped = data[:, :, 1]
fig, ax = plt.subplots()
cmap = plt.get_cmap('viridis', 14)
sp=ax.scatter(lons[:, :], lats[:, :], c=cropped[:, :], cmap=cmap)
fig.colorbar(sp)
plt.show()
