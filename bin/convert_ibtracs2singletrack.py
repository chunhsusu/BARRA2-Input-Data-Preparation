
""" 
Parse the IBTrACS v04 database, in netcdf format, and convert to 3 or 6-hourly ascii file SFdata_YYYYMMDDHH
containing hourly interpolated central pressure and cyclone track.

Date        Authors        Comments
====        =======        ========
22/10/2018    Chun-Hsu Su    First version
15/05/2025    Chun-Hsu Su    Add argparse
"""

import os, sys
import numpy as np
import numpy.ma as ma
from datetime import datetime as dt
from datetime import timedelta as delt
from netCDF4 import Dataset, num2date, date2num
from matplotlib.mlab import *
from scipy.interpolate import griddata
import pandas as pd
import argparse
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Valid pressure value range
MIN_PRES = 700
MAX_PRES = 1500

# Spatial domain range, taken from the land-mask mask ancillary of BARRA-R2
LON_MIN = 87.27
LON_MAX = 208.6
LAT_MIN = -59.18
LAT_MAX = 14.19

#####################
## METHODS
#####################
def breakup(dat):
    """
    Breakup the data into sections that do not contain any NaN or mask.
    
    Inputs:
        dat : np.array(float)
            An array of values that could be broken up into sections separated by NaN or masked values.
    
    Returns:
        dict contains the start and end indices and values of the sections.
    """
    istart = []
    iend = []
    val = []
    OUT = {}
    startc = False
    k = 0
    for i in range(len(dat)):
        # if there is valid data at this time step
        if not dat.mask[i]:
            # if not already trigger counter
            if not startc:
                val = []
                startc = True
                istart = i
                val.append(dat[i])
            else:
                val.append(dat[i])
        else:
            # if there is no valid data
            if startc:
                iend = i
                OUT[k] = {'start':istart,'end':iend,'values':val}
                k += 1
                startc = False
    if startc:
        iend = len(dat)
        OUT[k] = {'start':istart,'end':iend,'values':val}
    return OUT

def merge_sections(time, sections, hour_limit=6):
    """
    Merge sections.
    """
    nsec = len(sections)
    new_sections = {}
    c = 0
    for i in range(nsec-1):
        sec = sections[i]
        sec_nx = sections[i+1]
        tend = time[sec['end']-1]
        tstart = time[sec_nx['start']]
        tgap = tstart - tend
        tgap_h = tgap.total_seconds() /(60.*60.)
        if tgap_h <= hour_limit:
            if not c in new_sections.keys():
                new_sections[c] = {'start': sec['start'],
                        'end': sec_nx['end'],
                        'values': sec['values'] + sec_nx['values']}
            else:
                new_sections[c]['end'] = sec_nx['end']
                new_sections[c]['values'] += sec_nx['values']
        else:
            c += 1

    return new_sections

def interp_values(time, values, time_hourly, ignore_mask=False):
    """
    Interpolate the given timeseries (times, values) into hourly timeseries valid at times
    given by time_hourly.
    
    Inputs:
        time : np.array(float)
            Array of time as hours since 1858-11-17 00:00
            Source time grid.
        values : np.array(float)
            Array of values to be interpolated
        time_hourly : np.array(float)
            Array of time as hours since 1858-11-17 00:00
            Final time grid.
        ignore_mask : boolean
            Whether to ignore masked values.
            
    Returns:
        np.array(float)
        Interpolated values on the time_hourly grid
    """
            
    tunits = 'hours since 1858-11-17 00:00:00'
    time_num = date2num(time, tunits)
    time_hourly_num = date2num(time_hourly, tunits)
    values_interp = np.zeros((len(time_hourly_num),))
    values_interp = ma.array(values_interp, mask=(values_interp==0))

    if type(values.mask) == np.bool_:
        # no mask
        values_interp = griddata(time_num, values, time_hourly_num, method='linear')
    elif ignore_mask:
        iok = (values.mask==False)
        if iok.sum() == 0:
            # nothing to interpolate
            return values_interp
        elif iok.sum() == 1:
            tdiff = np.abs(time_hourly_num - time_num[iok])
            index = np.where(tdiff == tdiff.min())[0][0]
            if tdiff.min() < 2:
                values_interp[index] = values[iok]
            return values_interp
            #print("interp values = {:}".format(values_interp))
            #print("time_num = {:}".format(time_num))
            #print("time_hourly_num = {:}".format(time_hourly_num))
            #print("values = {:}".format(values))
        else:
            values_interp = griddata(time_num[iok], values[iok], time_hourly_num, method='linear')
    else:
        # has mask
        sections = breakup(values)
        for k in sections.keys():
            sec = sections[k]
            ia = sec['start']
            ib = sec['end']
            time_sec = time[ia:ib]
            time_sec_num = time_num[ia:ib]
            values_sec = values[ia:ib]

            if len(time_sec) == 1:
                timediff = np.abs(time_hourly_num - time_sec_num[0])
                if timediff.min() > 0.5:
                    continue
                a = np.where(timediff == timediff.min())[0][0]
                values_interp[a] = values_sec[0]
            else:
                t0 = time_sec[0]
                t1 = time_sec[-1]
                a = np.where(np.equal(time_hourly, dt(t0.year, t0.month, t0.day, t0.hour)))[0][0]
                b = np.where(np.equal(time_hourly, dt(t1.year, t1.month, t1.day, t1.hour)))[0][0]
                values_interp[a:b+1] = griddata(time_sec_num, values_sec, time_hourly_num[a:b+1], method='linear')
    return values_interp

def main(args):
    TSTART = dt.strptime(args.tstart, '%Y-%m-%d')
    TEND = dt.strptime(args.tend, '%Y-%m-%d')
    TEND = TEND + delt(hours=23)
    OUTDIR = args.outdir
    
    # Database file
    DBFILE = args.dbfile
    assert os.path.exists(DBFILE), f"{DBFILE} does not exist"
    
    # Output directory
    #assert not os.path.exists(OUTDIR), f"{OUTDIR} directory already exist. Create a different directory"
    
    # Open the file
    logging.info(f"Opening {DBFILE}")
    fid = Dataset(DBFILE,'r')

    # Total number of storms
    N = fid.variables['sid'].shape[0]
    logging.info(f"Total number of storm is, {N}")
               
    #==================================================
    # Iterate through every storm and interpolate the data onto hourly timegrid.
    # All the storms are saved in the dictionary STORMS
    #==================================================
    STORMS = {}
    for i in range(N):
        logging.info("Processing storm %d of %d..." % (i,N))
        nobs = fid.variables['numobs'][i]
        time = fid.variables['time'][i,0:nobs]
        time = num2date(time, fid.variables['time'].units)
        time = [dt(t.year, t.month, t.day, t.hour, t.minute, t.second) for t in time]
        #storm_serial = "".join(fid.variables['sid'][i,:])
        storm_serial = "".join([d.decode('utf-8') for d in fid.variables['sid'][i,:]])
        tt = fid.variables['track_type'][i,:]
        #track_type = "".join([d.decode('utf-8') for d in tt[tt.mask==False]])
        track_type = "".join([d.decode('utf-8') for d in tt.tolist() if d is not None])

        # check if storm within time range
        index = np.where( np.greater_equal(time, TSTART) & np.less_equal(time, TEND))[0]
        if len(index) == 0:
            logging.info("[X] Skip - outside time range")
            continue

        for centre in ["wmo", "bom", "wellington", "usa", "reunion", "nadi", "tokyo", "newdelhi", "cma", "hko", "imd"]:

            presname = '%s_pres' % centre
            latname = '%s_lat' % centre
            lonnae = '%s_lon' % centre
            if centre == 'wmo':
                latname = 'lat'
                lonname = 'lon'

            pres = fid.variables[presname][i,0:nobs]
            lat = fid.variables[latname][i,0:nobs]
            lon = fid.variables[lonname][i,0:nobs]
            
            if pres.mask.sum() < nobs:
                # Preferably use the WMO so if there is some record for wmo, just use wmo
                # else to proceed to use bom, wellington, etc
                logging.info("Using storm data from centre={:}".format(centre))
                break

        # Apply the pressure valid value mask
        pres_ma = ma.array(pres,mask=( (pres<=MIN_PRES) | (pres>=MAX_PRES) ) )

        if pres_ma.mask.sum() == nobs:
            logging.info("[X] Skip - no valid data")
            continue

        # Interpolate in hourly separately
        t0 = time[0]
        t1 = time[-1]
        time_hourly = pd.date_range(dt(t0.year, t0.month, t0.day, t0.hour), dt(t1.year, t1.month, t1.day, t1.hour), freq='1H')
        time_hourly = [dt(t.year, t.month, t.day, t.hour) for t in time_hourly]
        time_hourly = np.array(time_hourly)
        time = np.array(time)

        STORMS[storm_serial] = {'track_type': track_type,
                        'time': time_hourly,
                        'lat': interp_values(time, lat, time_hourly, ignore_mask=True),
                        'lon': interp_values(time, lon, time_hourly, ignore_mask=True),
                        'pres': interp_values(time, pres_ma, time_hourly, ignore_mask=True),
                        'centre': centre
                        }

    #=====================================
    ## Put STORMS into a single array for easy searching
    #=====================================
    time_array = np.array([])
    lat_array = np.array([])
    lon_array = np.array([])
    pres_array = np.array([])
    serial_array = np.array([])
    for n in STORMS:
        logging.info("Combining %s of %d..." % (n,len(STORMS)))
        time_array = np.ma.concatenate( (time_array,STORMS[n]['time'] ) )
        lat_array = np.ma.concatenate( (lat_array,STORMS[n]['lat'] ) )
        lon_array = np.ma.concatenate( (lon_array,STORMS[n]['lon'] ) )
        pres_array = np.ma.concatenate( (pres_array,STORMS[n]['pres'] ) )

        #serial = STORMS[n]['serial']
        #serial = serial.replace('N','0')
        #serial = serial.replace('S','1')
        #serial_array = np.concatenate( (serial_array, np.ones(len(STORMS[n]['time']))*int(serial) ) )

    # Convert pressure to Pa from hPa
    pres_array = pres_array * 100

    ########################
    # Write the STORMS into 6-hourly ascii files in OUTDIR/yyyy/mm
    ########################
    # The format is based on, 
    # /projects/access/nwpdir/share/APS2/OPS/control/Elements/gl/v101/Surface_BOGUS.elements
    INVALID = -9999
    tspan = pd.date_range(TSTART,TEND,freq='6h')
    for t in tspan:
        yyyy = t.year
        mm = t.month
        dd = t.day
        hh = t.hour
        t_dt = t.to_pydatetime()

        # Start of the 6-hour window
        t0 = t_dt - delt(hours=3)
        # End of the 6-hour window
        t1 = t_dt + delt(hours=2) + delt(minutes=59)
        # Find all the data that are within the 6-hour window and spatial domain
        index = np.where( (lat_array >= LAT_MIN) & (lat_array <= LAT_MAX) & (lon_array >= LON_MIN) & (lon_array <= LON_MAX) & np.greater_equal(time_array, t0) & np.less_equal(time_array, t1) )[0]

        # Initialise the output filename
        outdirpath = os.path.join(OUTDIR,"%04d" % yyyy,"%02d" % mm)
        if not os.path.exists(outdirpath):
            os.makedirs(outdirpath)
            
        basename = "SFdata_%04d%02d%02d%02d" % (yyyy,mm,dd,hh)
        outfilename = os.path.join(outdirpath,basename)
        # Start writing to the file
        fid = open(outfilename,'w')
        fid.write('Surface_TCBOGUS\n')
        for ii in index:
            if ma.is_masked(lat_array[ii]) or ma.is_masked(lon_array[ii]) or ma.is_masked(pres_array[ii]):
                continue
            if np.isnan(lat_array[ii]) or np.isnan(lon_array[ii]) or np.isnan(pres_array[ii]):
                continue


            thistime = time_array[ii]
            fid.write('%5d\n' % thistime.year)
            fid.write('%5d\n' % thistime.month)
            fid.write('%5d\n' % thistime.day)
            fid.write('%5d\n' % thistime.hour)
            fid.write('%5d\n' % thistime.minute)
            fid.write('%10.2f\n' % lat_array[ii])
            fid.write('%10.2f\n' % lon_array[ii])
            # MSL pressure
            fid.write('%10.2f\n' % pres_array[ii] )
            # wind direction
            fid.write('%10.2f\n' % INVALID)
            # wind speed
            fid.write('%10.2f\n' % INVALID)
            # air temperature
            fid.write('%10.2f\n' % INVALID)
            # relative humidity
            fid.write('%10.2f\n' % INVALID)
            # bulletin id
            fid.write('%5d\n' % 111)
        fid.write('Surface_TCBOGUS\n')
        fid.close()
        logging.info("Written %s" % outfilename)

#####################
# MAIN
#####################
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tstart", 
                        type=str,
                        default="1900-01-01",
                        help='Start day in the format of yyyy-mm-dd. '+\
                             'Only the storm between the time period (tstart, tend) are processed')
    parser.add_argument("--tend", 
                        type=str,
                        default="2100-01-01",
                        help='End day in the format of yyyy-mm-dd. '+\
                             'Only the storm between the time period (tstart, tend) are processed')
    parser.add_argument("--dbfile",
                        type=str,
                        help='IBTracs database file in netcdf format, such as IBTrACS.ALL.v04r01.nc')
    parser.add_argument("--outdir",
                        type=str,
                        default='/g/data/hd50/barra2/data/obs/tctracks/processed_v04r01_%s' % dt.now().strftime("%Y%m%d"),
                        help='Output directory')
    
    args = parser.parse_args()
    print(args.tstart)
    print(args.tend)
    print(args.outdir)
    print(args.dbfile)

    if args.tstart is None or  args.tend is None or  args.outdir is None or  args.dbfile is None:
        sys.exit(1)

    main(args)

