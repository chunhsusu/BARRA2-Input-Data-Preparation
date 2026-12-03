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

# run the ERA5 hres update
suitename=cb289_hres${yearmonth}
cylc install -O hres -O ${yearmonth} --workflow-name ${suitename}
cylc play ${suitename}

# run the ERA5 eda update 
suitename=cb289_eda${yearmonth}
cylc install -O eda -O ${yearmonth} --workflow-name ${suitename}
cylc play ${suitename}

# run the ERA5 hres-sst update
suitename=cb289_sst${yearmonth}
cylc install -O hres-sst -O ${yearmonth} --workflow-name ${suitename}
cylc play ${suitename}

# run the IBTRacs and ERA5 SM update
suitename=cb289_update${yearmonth}
cylc install -O ibtracs -O er5-soil -O ${yearmonth} --workflow-name ${suitename}
#cylc install -O er5-soil -O ${yearmonth} --workflow-name ${suitename}
cylc play ${suitename}

# run the ASCAT SM data update
#suitename=cb289_ascat${yearmonth}
#cylc install -O ascat -O ${yearmonth} --workflow-name ${suitename}
#cylc play ${suitename}

# run the IBTRacs only
#suitename=cb289_ibtracs${yearmonth}
#cylc install -O ibtracs -O ${yearmonth} --workflow-name ${suitename}
#cylc play ${suitename}

echo "DONE!"
