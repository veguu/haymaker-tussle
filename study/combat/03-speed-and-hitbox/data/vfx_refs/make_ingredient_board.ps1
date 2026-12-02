param([string]$Out)
$t = "$env:TEMP\claude-yt"
$refs = "C:\Users\spicy\OneDrive\Documents\Haymaker Tussle\study\combat\03-speed-and-hitbox\data\vfx_refs"
$work = "$env:TEMP\claude-yt\board"; New-Item -ItemType Directory -Force $work | Out-Null
Remove-Item "$work\*" -Force -ErrorAction SilentlyContinue
$mu = "$t\3R5WsLDp2f4\video720.mp4"; $fr = "$t\2fwT64lFtao\video_lowres.mp4"
$az = "$t\sfZyOKF50so\video720.mp4"; $ga = "$t\zP6MFM_SamU\video720.mp4"
# id, kind(v=video,i=image), source, time, crop "w:h:x:y", label
$sp = "$t\UwgyVQrlx_k\video720.mp4"; $st = "$t\pc7b7_unix8\video720.mp4"; $tt = "$t\ZHpLPijIamA\video720.mp4"
$jd = "$t\sUmnKwt9uyA\video720.mp4"; $hb = "$t\C2vCVdNRLms\video720.mp4"; $rd = "$t\Yde2yYu9_lM\video_lowres.mp4"
$it = "$t\obti3wLCshs\video_lowres.mp4"; $md = "$t\aSHcFlNOElE\video_lowres.mp4"
$F = 'iw:ih:0:0'
$tiles = @(
  @('P17','v',$sp,7.33,$F,'P17 Curling grey wind tubes (Serious Punch)'),
  @('P18','v',$sp,6.35,$F,'P18 Grey wind streaks sweeping the fist (Serious Punch)'),
  @('P19','v',$st,7.6,$F,'P19 Cel wind crescents, curled tips (Garou v Stinger)'),
  @('P20','v',$st,12.0,$F,'P20 Radial white impact strokes (Garou v Stinger)'),
  @('P21','v',$tt,3.5,$F,'P21 Radial streak halo behind (Garou v Tanktop)'),
  @('P22','v',$tt,19.0,$F,'P22 Flowing ribbons along the arm (Garou v Tanktop)'),
  @('P23','v',$jd,1.67,$F,'P23 Spark burst + streaked backdrop (Jotaro v DIO)'),
  @('P24','v',$jd,11.0,$F,'P24 White spray puffs per hit (Jotaro v DIO)'),
  @('P25','v',$hb,15.62,$F,'P25 Thick white C-ring round the fist (Human Battery)'),
  @('P26','v',$hb,21.0,$F,'P26 Shattered crack dome (Human Battery)'),
  @('P27','v',$hb,9.475,$F,'P27 White wind-swirl disc (Human Battery)'),
  @('P28','v',$rd,5.25,'iw:ih*0.3:0:ih*0.35','P28 Crackle burst + white-out (Raging Demon)'),
  @('P29','v',$it,8.3,$F,'P29 Dark splash shards at contact (Itadori)'),
  @('P30','v',$md,13.0,$F,'P30 Fist after-image smears (JoJo MUDA)'),
  @('P31','v',$hb,16.43,$F,'P31 Ring tunnel + grey smoke at the fist (Human Battery)')
)
$font = "fontfile='C\:/Windows/Fonts/arialbd.ttf'"
$i = 0
foreach ($x in $tiles) {
  $vf = "crop=$($x[4]),scale=480:270:force_original_aspect_ratio=decrease,pad=480:300:(ow-iw)/2:30:black,drawtext=$($font):text='$($x[5])':fontcolor=white:fontsize=17:x=8:y=7"
  $o = "$work\{0:D2}.png" -f $i
  if ($x[1] -eq 'v') { ffmpeg -hide_banner -loglevel error -y -ss $x[3] -i $x[2] -frames:v 1 -vf $vf $o }
  else { ffmpeg -hide_banner -loglevel error -y -i $x[2] -frames:v 1 -vf $vf $o }
  if (-not (Test-Path $o)) { "FAILED $($x[0])" }
  $i++
}
ffmpeg -hide_banner -loglevel error -y -framerate 1 -i "$work\%02d.png" -vf "tile=4x4:padding=4:color=gray" -frames:v 1 $Out
Test-Path $Out



