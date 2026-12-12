# favfilm.sh <ink_o start> <ink_m> <blue_o> <blue_m> <red_o> <red_m>: the whole comparison film from the six recordings
cd "$(dirname "$0")/.."
bash tools/pairfilm.sh ink ink_o $1 ink_m $2 10 2.3 "ORIGINAL (Marcid)"
bash tools/pairfilm.sh blue blue_o $3 blue_m $4 8.7 3.0 "ORIGINAL"
bash tools/pairfilm.sh red red_o $5 red_m $6 6.25 4.2 "ORIGINAL"
cd out/film; ffmpeg -v error -y -i ink_1.mp4 -i ink_2.mp4 -i blue_1.mp4 -i blue_2.mp4 -i red_1.mp4 -i red_2.mp4 -filter_complex "[0:v]split[a][b];[2:v]split[c][d];[4:v]split[e][f];[a][b][1:v][c][d][3:v][e][f][5:v]concat=n=9:v=1[v]" -map "[v]" -c:v libx264 -crf 21 -preset slow -movflags +faststart "../../Favourites comparison.mp4"
