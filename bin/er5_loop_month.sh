#!/usr/bin/bash

set -uex 

start=$1
hh=$2
start=$(date -d $start +%Y%m%d)
end=$(date -d "$start -1 day + 1 month" +%Y%m%d)

while [[ $start -le $end ]]
do
	yy=`echo $start | cut -c1-4`
	mm=`echo $start | cut -c5-6`
	dd=`echo $start | cut -c7-8`
	echo $yy $mm $dd
	get_er5.sh $yy $mm $dd $hh > /dev/null 
	start=$(date -d"$start + 1 day " +"%Y%m%d")
done
