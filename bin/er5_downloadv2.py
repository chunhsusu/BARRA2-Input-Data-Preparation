import cdsapi
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("year")
parser.add_argument("hour")
parser.add_argument("outfile")
args = parser.parse_args()
print (args)

months = [
            '01', '02', '03',
            '04', '05', '06',
            '07', '08', '09',
            '10', '11', '12',
        ]

if int(args.year) == 2024:
    months = ['12']
if int(args.year) == 2015:
    months = ['09', '10', '11', '12']

print("Doing months = {:}".format(months))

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
        'month': months,
        'day': [
            '01', '02', '03',
            '04', '05', '06',
            '07', '08', '09',
            '10', '11', '12',
            '13', '14', '15',
            '16', '17', '18',
            '19', '20', '21',
            '22', '23', '24',
            '25', '26', '27',
            '28', '29', '30',
            '31',
        ],
        'time': args.hour,
    },
    args.outfile)
