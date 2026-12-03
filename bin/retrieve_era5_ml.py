"""
 Utility to download single-level ERA5 data via CDS API.

 CDS api keywords are,
 https://confluence.ecmwf.int/display/CKB/Climate+Data+Store+%28CDS%29+API+Keywords

 January 2021

 To run,
export PYTHONPATH=$PYTHONPATH:/g/data/hd50/barra2/lib/python3.9/site-packages
"""
import os, sys
import cdsapi
from datetime import datetime as dt
from datetime import timedelta as delt
import argparse
import numpy as np
import copy
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--date",
        help='blackslash-separated date list in the yyyymmdd format')
parser.add_argument("--time",
        default="00/to/23/by/6",
        help="hour list, separated by blackslash")
parser.add_argument("--outfile",
        default='test.grib',
        help='Output filename')
parser.add_argument("--param",
        default="t/u/v/q/cc/clwc/ciwc/crwc/cswc",
        help="parameter list in terms of shortname, as per https://confluence.ecmwf.int/pages/viewpage.action?pageId=82870405#ERA5:datadocumentation-Table12. Default is the parameters needed to drive UM")
parser.add_argument("--area",
        default="17/85/-56/210",
        help="format is North/West/South/East or global")
parser.add_argument("--grid",
        default="0.25/0.25",
        help="format is latitude/longitude. default is 0.25. it is recommended to set the horizontal resolution to slightly lower than 0.28 degrees (about 30km), for example to 0.25 degrees, approximating the irregular grid spacing on the native Gaussian grid")
parser.add_argument("--levelist",
        default="1/to/137",
        help="format is lowestlevel/level1/level2/toplevel")
parser.add_argument("--check",
        action='store_true',
        help='check whether outfile.done file exists, if yes, skip')
args = parser.parse_args()

# mapping between shortname and param_id
param_map = {'u': 131,
        'v': 132,
        't': 130,
        'crwc': 75,
        'cswc': 76,
        'q': 133,
        'clwc': 246,
        'ciwc': 247,
        'cc': 248}

# construct the cdi aps mars request
request = {}
request['type'] = 'an'
request['levtype'] = 'ml'
request['stream'] = 'oper'
request['time'] = args.time
if not args.area == 'global':
    request['area'] = args.area
request['grid'] = args.grid
request['levelist'] = args.levelist
request['data_format'] = 'grib'

# work out the parameter list
params = args.param.split("/")
paramids = [str(param_map[p]) for p in params]
request['param'] = '/'.join(paramids)

# check that all the dates either in reanalysis-era5-complete or in
# reanalysis-era5.1-complete collection
dates = np.array([dt.strptime(t, '%Y%m%d') for t in args.date.split("/")])
years = [t.year for t in dates]
groups = []
for y in years:
    if y < 2000 or y > 2006:
        groups.append(1)
    else:
        groups.append(2)

requests = {}
groups = np.array(groups)
for g in np.unique(groups):
    js = np.where(groups == g)[0]
    request_copy = copy.deepcopy(request)
    request_copy['date'] = [t.strftime('%Y-%m-%d') for t in dates[js]]
    if g == 1:
        requests['reanalysis-era5-complete'] = request_copy
    else:
        requests['reanalysis-era5.1-complete'] = request_copy

outfile_templ = args.outfile
if len(requests) > 1:
    outfile_templ = outfile_templ+'.$N$'
 
c = cdsapi.Client()
for i,k in enumerate(requests.keys()):
    outfile = outfile_templ.replace("$N$", str(i+1))
    touchfile = outfile.'.done'
    
    if args.check and os.path.exists(touchfile):
        print("Already done {:}: skip {:}".format(outfile, requests[k]))
        continue

    print("Doing {:}, {:}, {:}".format(k, outfile, requests[k]))
    c.retrieve(k, requests[k], outfile)
    print("....completed")
    Path(touchfile).touch()

