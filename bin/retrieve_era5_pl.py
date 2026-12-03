"""
 Utility to download pressure-level ERA5 data via CDS API.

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
parser.add_argument("--year", help='slash separated years Y1/Y2/Y3')
parser.add_argument("--month", help='slash separated months M1/M2/M3')
parser.add_argument("--day", help='slash separated days D1/D2')
parser.add_argument("--time", 
                    default="00/06/12/18",
                    help='slash separated hours H1/H2')
parser.add_argument("--outfile",
        default='test.grib',
        help='Output filename')
parser.add_argument("--param",
        default="temperature/u_component_of_wind/v_component_of_wind/specific_humidity/specific_cloud_liquid_water_content/specific_cloud_ice_water_content/fraction_of_cloud_cover/specific_rain_water_content/specific_snow_water_content",
        help="slash parameter list in terms of CDS name, as per https://confluence.ecmwf.int/pages/viewpage.action?pageId=82870405#ERA5:datadocumentation-Table9. Default is the parameters needed to drive UM")
parser.add_argument("--area",
        default="17/85/-56/210",
        help="format is North/West/South/East or global")
parser.add_argument("--levelist",
    default="1/2/3/5/7/10/20/30/50/70/100/125/150/175/200/225/250/300/350/400/450/500/550/600/650/700/750/775/800/825/850/875/900/925/950/975/1000",
    help="slash separated pressure levels in hPa")
parser.add_argument("--grid",
        default="0.25/0.25",
        help="format is latitude/longitude. default is 0.25. it is recommended to set the horizontal resolution to slightly lower than 0.28 degrees (about 30km), for example to 0.25 degrees, approximating the irregular grid spacing on the native Gaussian grid")
parser.add_argument("--check",
        action='store_true',
        help='check whether outfile.done file exists, if yes, skip')
parser.add_argument("--ensemble",
        action='store_true',
        help='check if asking for 10 ensemble members, else the deterministic reanalysis')
parser.add_argument("--ensemblemean",
        action="store_true",
        help='check whether to include ensemble mean of the EDA. This flag is only used when --ensemble is used.')
parser.add_argument("--timeout",
        default=1200,
        help="Time out for CDS retrieval")
args = parser.parse_args()

# construct the cdi aps mars request
request = {}
if not args.year is None:
    request['year'] = args.year.split('/')
if not args.month is None:
    request['month'] = ['%02d' % int(m) for m in args.month.split('/')]
if not args.day is None:
    request['day'] = ['%02d' % int(d) for d in args.day.split('/')]
if not args.time is None:
    request['time'] = ['%02d:00' % int(h) for h in args.time.split('/')]
if args.ensemble:
    request['product_type'] = 'ensemble_members'
    if args.ensemblemean:
        request['product_type'] = ['ensemble_mean', 'ensemble_members']
else:
    request['product_type'] =  'reanalysis'
if not args.area == 'global':
    request['area'] = [float(a) for a in args.area.split("/")]
request['grid'] = [float(g) for g in args.grid.split("/")]
request['data_format'] = 'grib'

# work out the parameter list
request['variable'] = args.param.split('/')
request['pressure_level'] = args.levelist.split('/')

for k in request.keys():
    if len(request[k]) == 1:
        request[k] = request[k][0]

outfile = args.outfile
touchfile = outfile+'.done'
c = cdsapi.Client(timeout=args.timeout, verify=False)
if args.check and os.path.exists(touchfile):
    print("Already done {:}: skip {:}".format(outfile, request))
    sys.exit(0)

print("Doing request {:}".format(request))
c.retrieve('reanalysis-era5-pressure-levels', request, outfile)
print("....completed")
Path(touchfile).touch()


