# burst.sh video start length cols rows out [crop] [width]: only frames that changed, so a fast effect fills the sheet
ffmpeg -v error -y -ss $2 -t $3 -i "$1" -vf "mpdecimate=hi=1200:lo=600:frac=0.1,${7:-null},scale=${8:-700}:-1,tile=$4x$5" -fps_mode vfr -frames:v 1 "$6"
