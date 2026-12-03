# vsheet.sh video start length fps cols rows out [crop]
ffmpeg -v error -y -ss $2 -t $3 -i "$1" -vf "fps=$4,${8:-null},scale=${9:-620}:-1,tile=$5x$6" -frames:v 1 "$7"
