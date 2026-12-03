"""
 Scans the era5 grib file, and writes
 the statistics per variable per time step per level to a csv
 file.

 Chun-Hsu Su, 24 Nov 2021.
"""

import os, sys
import numpy as np
import matplotlib.pyplot as plt
import glob
from pathlib import Path
import pygrib
import argparse

# main
parser = argparse.ArgumentParser()
parser.add_argument("--infile", nargs='?')
parser.add_argument("--outlog", nargs="?", default='test.log')
args = parser.parse_args()

file = args.infile
outlog = args.outlog

fout = open(outlog, 'w')

gr = pygrib.open(file)
bn = os.path.basename(file)
for i, msg in enumerate(gr):
    cfname = msg.cfNameECMF
    varname = msg.cfVarName
    paramid = msg.paramId
    pertN = msg.perturbationNumber
    name = msg.cfName
    time = msg.analDate
    values = msg.values
    vmin = values.min()
    vmax = values.max()
    vmean = values.mean()
    vstd = values.std()
    level = msg.level
    if 'mask' in dir(values):
        nvalid = (values.mask==False).sum()
    else:
        nvalid = values.size

    t = time.strftime('%Y/%m/%d %H:%M:%S')
    fout.write('%s,%s,%s,%d,%d,%3.3f,%3.3f,%3.3f,%3.3f,%d\n' % (bn, varname, t, pertN, level, vmin, vmax, vmean, vstd, nvalid))

fout.close()
print("SUCCESSFULLY Written to {:}".format(outlog))
