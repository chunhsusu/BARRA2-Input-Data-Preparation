#! /bin/bash
# Written by Imtiaz Dharssi, Sep 2021
#. ./um_env_setup

set -uex 

yy=$1
mm=$2
dd=$3
hh=$4

dir=${ec_spread}/$yy/${yy}${mm}${dd}${hh}

cd $dir

rm -f out*.grib ens*.nc *.ff
grib_copy er5.grib 'out_[dataType]_[shortName].grib'

# if the ensemble mean does not exist compute ensemble mean from the ensemble members
# this is what we found with the valid time 2008090206
vars="stl1 stl2 stl3 stl4 swvl1 swvl2 swvl3 swvl4"
for i in $vars; do
	if [ ! -f out_em_${i}.grib ]; then
		echo "WARNING - For $yy$mm$dd$hh - ensemble mean data does not exist for $i"
		cdo -splitrec out_an_${i}.grib out_em_${i}.ens_
		cdo -ensmean out_em_${i}.ens_* out_em_${i}.grib
		rm out_em_${i}.ens_*
	fi
done

for i in $vars; do
	cdo -sub out_an_${i}.grib out_em_${i}.grib test_${i}.grib # subtract ensemble mean	
done
rm out*.grib 

n="0 1 2 3 4 5 6 7 8 9"
for i in $n; do 
        let k=$i+1
	for v in $vars; do
		grib_copy -w count=$k test_${v}.grib test_${v}${i}.grib 
		grib_to_netcdf  test_${v}${i}.grib -o test_${v}${i}.nc
	done
	cdo expr,'smc1=swvl1*1000.0*0.10' test_swvl1${i}.nc test_smc1${i}.nc  # rescale Vol soil moisture (m3/m3) to Kg/m2 
	cdo expr,'smc2=swvl2*1000.0*0.25' test_swvl2${i}.nc test_smc2${i}.nc 
	cdo expr,'smc3=swvl3*1000.0*0.65' test_swvl3${i}.nc test_smc3${i}.nc 
	cdo expr,'smc4=swvl4*1000.0*2.00' test_swvl4${i}.nc test_smc4${i}.nc 
	cdo merge test_smc?${i}.nc test_stl?${i}.nc ens${i}.nc
done
rm -f test*.nc test*.grib




