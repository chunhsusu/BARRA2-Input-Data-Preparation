#!/bin/bash
#
# Usage: run_update.sh yyyy mm
# to update the input data for a particular month
#

set -x

yearmonth=$1
action=$2

conf=opt/rose-suite-${yearmonth}.conf

rm ${conf}

START_CYCLE=${yearmonth}01T0000Z
END_CYCLE=${START_CYCLE}

suitename=cb289_sst${yearmonth}

echo "# $0 $1 $2" >> ${conf}
echo "[template variables]" >> ${conf}
echo "START_CYCLE=\"${START_CYCLE}\"" >> ${conf}
echo "END_CYCLE=\"${END_CYCLE}\"" >> ${conf}


if [ "$action" == "reload" ]; then
	suitename=cb289_sst${yearmonth}
	cylc vr -O hres-sst -O ${yearmonth} ${suitename}

	exit 0
fi

# run the ERA5 hres-sst update
cylc install -O hres-sst -O ${yearmonth} --workflow-name ${suitename}
cylc play ${suitename}

echo "DONE!"
