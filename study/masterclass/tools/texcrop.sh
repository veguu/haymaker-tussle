# texcrop.sh out.jpg 511 2713 ...: those numbers of the VFX Studio catalogue, big, on one picture
V="/c/Users/spicy/Downloads/LIH.FOLK.VAULT.V2.FULL/LihFolk Vault V2/LihFolk Vault V2/63 VFX Creation/VFX Studio Texture Sheets"; O=$1; shift; T=$(mktemp -d); i=0
for n in "$@"; do s=$(( (n-1)/105+1 )); k=$(( (n-1)%105 )); c=$((k%15)); r=$((k/15)); ffmpeg -nostdin -v error -y -i "$V/sheet$(printf %02d $s).jpg" -vf "crop=106:81:$(awk "BEGIN{print int($c*106.45)}"):$(awk "BEGIN{print int($r*81.8)}"),scale=212:-1:flags=lanczos" "$T/$(printf %03d $i).png"; i=$((i+1)); done
ffmpeg -nostdin -v error -y -i "$T/%03d.png" -vf "tile=9x$(( (i+8)/9 ))" -frames:v 1 "$O"; rm -r "$T"
