import cdsapi
import argparse
import calendar

parser = argparse.ArgumentParser()
parser.add_argument("year")
parser.add_argument("month")
parser.add_argument("hour")
parser.add_argument("outfile")
args = parser.parse_args()
print (args)

# give you the numebr of days for a given year/month
nday = calendar.monthrange(int(args.year), int(args.month))[1]
print (nday)

days = [f"{i:02d}" for i in range(1,nday+1)]

c = cdsapi.Client(timeout=600, verify=False)

c.retrieve(
    'reanalysis-era5-single-levels',
    {
        'product_type': [
            'ensemble_mean', 'ensemble_members',
        ],
        'format': 'grib',
        'variable': [
            'soil_temperature_level_1', 'soil_temperature_level_2', 'soil_temperature_level_3',
            'soil_temperature_level_4', 'volumetric_soil_water_layer_1', 'volumetric_soil_water_layer_2',
            'volumetric_soil_water_layer_3', 'volumetric_soil_water_layer_4',
        ],
        'year': args.year,
        'month': args.month,
        'day': days,
        'time': args.hour,
    },
    args.outfile)
