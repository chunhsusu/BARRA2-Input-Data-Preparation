#!/usr/bin/bash

set -uex 

start=$1
end=$2
hh=$3
start=$(date -d $start +%Y%m%d)
end=$(date -d $end +%Y%m%d)

while [[ $start -le $end ]]
do
	yy=`echo $start | cut -c1-4`
	mm=`echo $start | cut -c5-6`
	dd=`echo $start | cut -c7-8`
	echo $yy $mm $dd
	get_er5.sh $yy $mm $dd $hh > /dev/null # &
#	./get_er5.sh $yy $mm $dd 06 > /dev/null &
#	./get_er5.sh $yy $mm $dd 12 > /dev/null &
#	./get_er5.sh $yy $mm $dd 18 > /dev/null &
	start=$(date -d"$start + 1 day " +"%Y%m%d")
#	wait
done
