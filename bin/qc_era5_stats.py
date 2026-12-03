"""
 Plot the stats csv files created by scan_era5.py
 And does a few simple checks on the timeseries of the
 statistics.

 To run,
 python plot_era5_stats.py --csv era5_stats.sfc.csv --outdir fig/sfc --outlog era5_stats.sfc.qc.log

 Chun-Hsu Su, 19 Nov 2021
"""
import os, sys
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime as dt
import argparse
# main
parser = argparse.ArgumentParser()
parser.add_argument("--csv", nargs='?')
parser.add_argument("--outdir", nargs='?', help='Directory for writing the timeseries plots for each variable, each level')
parser.add_argument("--outlog", nargs='?', help='Text to write out the QC checks')
args = parser.parse_args()

infile = args.csv
outdir = args.outdir
outlog = args.outlog

outlog = os.path.join(outdir, outlog)

fid = open(infile, 'r')
fout = open(outlog, 'w')
lines = fid.readlines()

data = {}
for line in lines:
    line = line.strip()
    toks = line.split(',')
    var = toks[1]

    if not var in data.keys():
        data[var] = {}

    pert = int(toks[3])
    if not pert in data[var].keys():
        data[var][pert] = {}

        lev = float(toks[4])
        if not lev in data[var][pert].keys():
            data[var][pert][lev] = {}
            for v in ['time', 'vmin', 'vmax', 'vmean', 'vstd', 'nvalid']:
                data[var][pert][lev][v] = []

        data[var][pert][lev]['time'].append(dt.strptime(toks[2], '%Y/%m/%d %H:%M:%S'))
        data[var][pert][lev]['vmin'].append(float(toks[4]))
        data[var][pert][lev]['vmax'].append(float(toks[5]))
        data[var][pert][lev]['vmean'].append(float(toks[6]))
        data[var][pert][lev]['vstd'].append(float(toks[7]))
        data[var][pert][lev]['nvalid'].append(float(toks[8]))


for var in data.keys():
    for pert in data[var].keys():
        for lev in data[var][pert].keys():
            # analyse that there is no irregular time steps
            time = data[var][pert][lev]['time']
            time_diff = np.diff(time)
            time_diff_uniq = np.unique(time_diff)
            if len(time_diff_uniq) > 1:
                for tu in time_diff_uniq:
                   iwhere = np.where(np.equal(time_diff, tu))[0]
                   fout.write("[ERROR] Irregular timestep in {:}: pert={:}, lev={:}, {:}\n".format(var, pert, lev, np.array(time)[iwhere]))
    
                fout.close()
                print("ERROR - see {:}".format(outlog))
                sys.exit(0)

            # analyse that there is right valid data size for all time steps
            nvalid = data[var][pert][lev]['nvalid']
            nvalid_uniq = np.unique(nvalid)
            if len(nvalid_uniq) > 1:
                for n in nvalid_uniq:
                   iwhere = np.where(np.equal(nvalid, n))[0]
                   fout.write("[ERROR] Irregular data size in {:}: pert={:}, lev={:}, {:}\n".format(var, pert, lev, np.array(nvalid)[iwhere]))
                fout.close()
                print("ERROR - see {:}".format(outlog))
                sys.exit(0)

fout.write("[OK] Regular time check\n")
fout.write("[OK] Regular valid data size check\n")

for var in data.keys():
    for pert in data[var].keys():
        for lev in data[var][pert].keys():
            for v in ['vmin', 'vmax', 'vmean', 'vstd']:
                vd = data[var][pert][lev][v]
                if np.isnan(vd).sum() > 0:
                    fout.write("[NaN] {:}: {:}\n".format(var, lev))
                    fout.close()
                    print("ERROR - see {:}".format(outlog))
                    sys.exit(0)

fout.write("[OK] NaN check\n")

# plot for visual checks
for var in data.keys():
    for pert in data[var].keys():
        for lev in data[var][pert].keys():
            fig = plt.figure(figsize=(14,10))
            for i, v in enumerate(['vmin', 'vmax', 'vmean', 'vstd']):
                ax = plt.subplot(4,1,i+1)
                ax.plot(data[var][pert][lev]['time'], data[var][pert][lev][v])
                ax.set_ylabel(v)
                if i == 0:
                    ax.set_title('{:}: lev={:}'.format(var, lev))

                # check for problem by looking at the derivatives
                v_diff = np.diff(data[var][pert][lev][v])
                # if all zeros, there is no variability and it's OK
                if v_diff.sum() == 0:
                    continue
                else:
                    sigma = v_diff.std()
                    v_diff_abs = np.abs(v_diff)
                    thres = 10*sigma
                    if (v_diff_abs > thres).sum() > 0:
                        iwhere = np.where(v_diff_abs > thres)[0]
                        ts = [t.strftime('%Y%m%dT%H%M') for t in np.array(data[var][pert][lev]['time'])[iwhere]]
                        fout.write("[WARNING] deriv > thres: {:}, pert={:}, lev={:}, stat={:}, {:}\n".format(var, pert, lev, v, "/".join(ts)))

            outfile = os.path.join(outdir, '%s.pert%d.lev%d.png' % (var, pert, int(lev)))
            plt.savefig(outfile)
        print("Plot to {:}".format(outfile))
        plt.close()

fout.close()
print("Written QC to {:}".format(outlog))
