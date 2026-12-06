#!/bin/bash
# Usage: make_video.sh <dir-with-f-N.png> <out.mp4> [seconds-per-frame]
set -e; dir=$1; out=$2; D=${3:-3.2}; MUSIC=$(dirname "$0")/assets/music.wav
n=$(ls $dir/f-*.png | wc -l); inputs=""; filt=""
for i in $(seq 0 $((n-1))); do inputs="$inputs -loop 1 -framerate 30 -t $D -i $dir/f-$i.png"
 filt="$filt[$i:v]scale=1188:2112,zoompan=z='min(zoom+0.0006,1.06)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1,format=yuv420p,trim=duration=$D[v$i];"; done
prev=v0; for i in $(seq 1 $((n-1))); do off=$(python3 -c "print(round($i*($D-0.5),2))"); filt="$filt[$prev][v$i]xfade=transition=fade:duration=0.5:offset=$off[x$i];"; prev=x$i; done
total=$(python3 -c "print(round($n*($D-0.5)+0.5,2))")
ffmpeg -y -loglevel error $inputs -stream_loop -1 -i $MUSIC -filter_complex "${filt%;}" -map "[$prev]" -map $n:a -af "afade=t=in:d=0.6,afade=t=out:st=$(python3 -c "print($total-1.5)"):d=1.5" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 160k -t $total -movflags +faststart $out
echo "$out $total"
