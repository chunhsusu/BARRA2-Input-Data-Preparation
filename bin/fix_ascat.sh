#!/bin/bash
#
# Reorganise the downloaded EUMETSAT product ASCAT H29 soil moisture files
# into 6-hourly analysis windows
# Script original by SR, and modified by CHS
# 1 June 2026
#

# ==================================
# environment variables
# ==================================
# SRC_DIR - source directory containing downloaded data files, organised as 
#           SRC_DIR/YEAR/MONTH/DAY/*.bufr
# DEST_DIR - destination directory 
# DAY_FIRST_CYCLE - first cycle for a given day
# DAY_LAST_CYCLE = last cycle for a given day
#

set -eux

ASCAT_SOURCE_DIR=${SRC_DIR}/*/*/*  # organised as YEAR/MONTH/DAY
dstart=$DAY_FIRST_CYCLE
dend=$DAY_LAST_CYCLE
destp=${DEST_DIR}

while [[ $dstart -le $dend ]]; do
  cycle=$(date -d "${dstart:0:8} ${dstart:8:2}00" "+%Y%m%dT%H%MZ")
  mkdir -p ${destp}/${cycle}/bufr/ascatq/ || true
  destf=${destp}/${cycle}/bufr/ascatq/ascatq.bufr

  if [ -e ${destp}/${cycle}/bufr/ascatq/ascatq.done.* ]; then
	 echo "Skip - $destf should already exist"
	 dstart=$(date -d "${cycle:0:8} ${cycle:9:2}00 +6 hours" "+%Y%m%d%H")
	 continue
  fi

  if [ -e ${destf} ]; then
	  echo "Deleting old ${destf}"
	  rm ${destf}
  fi
  
  #Loop over the cycle hours
  now=$(date -d "${dstart:0:8} ${dstart:8:2}00 -3 hours" "+%Y%m%d%H")
  nfiles_total=0
  for i in 1 2 3 4 5 6; do
    nfiles=$(ls $ASCAT_SOURCE_DIR/W_IT*_20*_${now}*_20*_*.bufr 2>/dev/null | wc -l)
    if [ $nfiles -gt 0 ]; then
        cat $ASCAT_SOURCE_DIR/W_IT*_20*_${now}*_20*_*.bufr >> $destf
    fi
    nfiles_total=$(( nfiles_total + nfiles ))
    now=$(date -d "${now:0:8} ${now:8:2}00 +1 hour" "+%Y%m%d%H")
  done

  touch ${destp}/${cycle}/bufr/ascatq/ascatq.done.${nfiles_total}

  dstart=$(date -d "${cycle:0:8} ${cycle:9:2}00 +6 hours" "+%Y%m%d%H")
done 

echo "Success - All done!"
exit 0
