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
import calendar
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--year", help='slash separated years Y1/Y2/Y3')
parser.add_argument("--month", help='slash separated months M1/M2/M3')
parser.add_argument("--day", help='slash separated days D1/D2')
parser.add_argument("--time", help='slash separated hours H1/H2')
parser.add_argument("--outfile",
        default='test.grib',
        help='Output filename')
parser.add_argument("--param",
        default="geopotential/land_sea_mask/skin_temperature/surface_pressure/soil_temperature_level_1/soil_temperature_level_2/soil_temperature_level_3/soil_temperature_level_4/volumetric_soil_water_layer_1/volumetric_soil_water_layer_2/volumetric_soil_water_layer_3/volumetric_soil_water_layer_4/sea_ice_cover/snow_depth",
        help="slash comma parameter list in terms CDS name, as per https://confluence.ecmwf.int/pages/viewpage.action?pageId=82870405#ERA5:datadocumentation-Table12. Default is the parameters needed to drive UM")
parser.add_argument("--area",
        default="17/85/-56/210",
        help="format is North/West/South/East or global")
parser.add_argument("--grid",
        default="0.25/0.25",
        help="format is latitude/longitude. default is 0.25. it is recommended to set the horizontal resolution to slightly lower than 0.28 degrees (about 30km), for example to 0.25 degrees, approximating the irregular grid spacing on the native Gaussian grid")
parser.add_argument("--check",
        action='store_true',
        help='check whether outfile.done file exists, if yes, skip')
parser.add_argument("--era5land",
        action="store_true",
        help='Use era5-land reanalysis')
parser.add_argument("--ensemble",
        action="store_true",
        help='check whether to use 10 ensemble members, else use deterministic reanalysis')
parser.add_argument("--ensemblemean",
        action="store_true",
        help='check whether to include ensemble mean of the EDA. This flag is only used when --ensemble is used.')
args = parser.parse_args()

# construct the cdi aps mars request
request = {}
if not args.year is None:
    request['year'] = args.year.split('/')
if not args.month is None:
    request['month'] = ['%02d' % int(m) for m in args.month.split('/')]
else:
    request['month'] = ["%02d"% int(m) for m in range(1,13)]
if not args.day is None:
    request['day'] = ['%02d' % int(d) for d in args.day.split('/')]
else:
    assert not args.month is None, "ERROR: If --day is not given, --month and --year must be given and they must be singular"
    request['day'] = ['%02d' % int(d) for d in range(1, calendar.monthrange(int(args.year), int(args.month))[1]+1)]

if not args.time is None:
    request['time'] = ['%02d:00' % int(h) for h in args.time.split('/')]
if args.ensemble:
    request['product_type'] = 'ensemble_members'
    if args.ensemblemean:
        request['product_type'] = ['ensemble_mean', 'ensemble_members']
else:
    request['product_type'] = 'reanalysis'
if not args.area == 'global':
    request['area'] = [float(a) for a in args.area.split("/")]
request['grid'] = [float(g) for g in args.grid.split("/")]
request['data_format'] = 'grib'

# work out the parameter list
request['variable'] = args.param.split('/')

for k in request.keys():
    if len(request[k]) == 1:
        request[k] = request[k][0]

outfile = args.outfile
touchfile = outfile + '.done'
if args.check and os.path.exists(touchfile):
    print("Already done {:}: skip {:}".format(outfile, request))
    sys.exit(0)

c = cdsapi.Client(timeout=600, verify=False)
print("Doing request {:}".format(request))
if args.era5land:
    c.retrieve('reanalysis-era5-land', request, outfile)
else:
    c.retrieve('reanalysis-era5-single-levels', request, outfile)

print("....completed")
Path(touchfile).touch()


