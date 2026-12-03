#!/bin/bash
#
# Usage: run_update.sh yyyy mm
# to update the input data for a particular month
#
# This is used for allowing BARRA2 to run the last cycles of a given month
#

set -x

year=$1
month=$2

# number of days in this month
nday=`cal ${month} ${year} | awk 'NF {DAYS = $NF}; END {print DAYS}'`

yearmonth=${year}`printf "%02d" $month`
conf=opt/rose-suite-${yearmonth}-prelim.conf

START_CYCLE=${yearmonth}01T0000Z
END_CYCLE=${yearmonth}02T0000Z

echo "# $0 $1 $2" >> ${conf}
echo "[template variables]" >> ${conf}
echo "START_CYCLE=\"${START_CYCLE}\"" >> ${conf}
echo "END_CYCLE=\"${END_CYCLE}\"" >> ${conf}

# run the ERA5 hres update
suitename=cb289_hres-prelim${yearmonth}
cylc install -O hres-prelim -O ${yearmonth}-prelim --workflow-name ${suitename}
cylc play ${suitename}

# run the ERA5 eda update 
suitename=cb289_eda-prelim${yearmonth}
cylc install -O eda-prelim -O ${yearmonth}-prelim --workflow-name ${suitename}
cylc play ${suitename}

# run the ERA5 hres-sst update
suitename=cb289_sst-prelim${yearmonth}
cylc install -O hres-sst-prelim -O ${yearmonth}-prelim --workflow-name ${suitename}
cylc play ${suitename}

# run the ERA5 EDA-sst update
suitename=cb289_eda-sst-prelim${yearmonth}
cylc install -O eda-sst-prelim -O ${yearmonth}-prelim --workflow-name ${suitename}
cylc play ${suitename}

echo "DONE!"
