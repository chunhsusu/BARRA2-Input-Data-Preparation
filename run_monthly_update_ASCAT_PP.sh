#!/bin/bash
#
# Usage: run_update.sh yyyy mm
# to update the input data for a particular month
#

set -x

year=$1
month=$2

# number of days in this month
nday=`cal ${month} ${year} | awk 'NF {DAYS = $NF}; END {print DAYS}'`

yearmonth=${year}`printf "%02d" $month`
conf=opt/rose-suite-${yearmonth}.conf

START_CYCLE=${yearmonth}01T0000Z
END_CYCLE=${yearmonth}${nday}T0000Z

echo "# $0 $1 $2" >> ${conf}
echo "[template variables]" >> ${conf}
echo "START_CYCLE=\"${START_CYCLE}\"" >> ${conf}
echo "END_CYCLE=\"${END_CYCLE}\"" >> ${conf}

# run the ASCAT SM data update
suitename=cb289_ascatPP${yearmonth}
cylc install -O ascatPP -O ${yearmonth} --workflow-name ${suitename}
cylc play ${suitename}

echo "DONE!"
