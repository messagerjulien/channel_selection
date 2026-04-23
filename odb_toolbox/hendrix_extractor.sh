#!/bin/bash

cd /cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER
for h in 03 06 09 12
do
for i in 29
do
for k in 00 06 12 18
do
cd /cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER
mkdir 2025${h}${i}T${k}00A
cd 2025${h}${i}T${k}00A
nom="NO_SAVE/vortex/arpege/4dvarfr/OPER/2025${h}${i}T${k}00A/screening/odb-ecma.screening.iasi.tgz"
chemin="/chaine/mxpt/mxpt001/vortex/arpege/4dvarfr/OPER/2025/$h/$i/T${k}00A/screening/odb-ecma.screening.iasi.tgz"
export nom
export chemin
mkdir screening
cd screening
if [ -d "ecma-iasi" ]
then
echo "ecma-iasi does exist."
else
#touch 202506${i}T${k}00A/screening/odb-ecma.screening.iasi.tgz
python3 ~/channel_selection/odb_toolbox/extract.py
tar -xvf odb-ecma.screening.iasi.tgz
mv HIDDEN* ecma-iasi
fi
cd ecma-iasi
if [ -s "iasi_2025${h}${i}${k}_s.nc" ]
then
echo "iasi_2025${h}${i}${k}_s.nc exists and not empty"
else
echo "yall"
odbsql -v ~/channel_selection/odb_toolbox/requests/requete.txt -f unetcdf -o iasi_2025${h}${i}${k}_s.nc
fi
done
done
done
