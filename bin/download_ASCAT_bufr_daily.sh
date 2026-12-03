#!/bin/bash
# Credit to Siyuan Tian for initial version
#
set -x

#
# Environment variables are,
# FTP_SERVER - eumetsat FTP url
# FTP_USER - eumetsat account username
# FTP_PASS - password
# FTP_DIR - relative directory on the ftp server
# DEST_DIR - local directory to download the data files
# DATE - current date
#

vars=(FTP_SERVER FTP_USER FTP_PASS FTP_DIR DEST_DIR DATE)

for v in "${vars[@]}"; do 
	if [[ -v $v ]]; then 
		echo "$v is set"
	else
		echo "$v is NOT set"
		exit 2
	fi 
done

if [ ! -d "$DEST_DIR" ]; then
       mkdir -p $DEST_DIR
fi

# check if files have already been downloaded
if [ -f ${DEST_DIR}/${DATE}.done ]; then
	echo "Already downloaded - skip"
	exit 0
fi

lftp -u "$FTP_USER","$FTP_PASS" "$FTP_SERVER" <<EOF
cd $FTP_DIR
mirror --include-glob=W_IT-HSAF-ROME,SAT,SSM-ASCAT-METOP*-12.5km-H29_C_LIIB_$DATE*.bufr --verbose --parallel=2 --use-pget-n=4 --no-overwrite --target-directory=$DEST_DIR
bye
EOF

if [ $? -eq 0 ]; then
	nfiles=`ls ${DEST_DIR}/*.bufr | wc -l`

	if [[ $nfiles -eq 0 ]]; then
		echo "ERROR: Zero files downloaded"
		exit 2
	else
		echo "Number of files downloaded: "`ls ${DEST_DIR}/*.bufr | wc -l`
		touch ${DEST_DIR}/${DATE}.done
		exit 0
	fi
else
	echo "lftp FAILED"
	exit 2
fi
