#!/bin/bash
# build.sh <name> <photo> <seconds-per-scene> <end-seconds>
set -e; N=$1; P=$2; D=$3; E=$4; O=out/$N; n=$(ls $O/o*.png|wc -l); last=$((n-1))
T=$(python3 -c "print($D*$last+$E)")
# slow push-in on one photo filling the top 1150 px (panel covers the rest)
ffmpeg -y -loglevel error -loop 1 -i ../../public/images/$P -t $T -vf "scale=2160:2300:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:2300,zoompan=z='1+0.06*on/($T*30)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1150:fps=30,pad=1080:1920:0:0:white,format=yuv420p" $O/bg.mp4
args=(-i $O/bg.mp4); fc="[0:v]null[v0]"
for i in $(seq 0 $last); do
  st=$(python3 -c "print($i*$D)"); en=$(python3 -c "print($T if $i==$last else ($i+1)*$D)")
  args+=(-loop 1 -t $T -i $O/o$i.png)
  fc+=";[$((i+1)):v]format=rgba,fade=t=in:st=$st:d=0.5:alpha=1$( [ $i -lt $last ] && echo ",fade=t=out:st=$(python3 -c "print($en-0.4)"):d=0.4:alpha=1" || true)[f$i];[v$i][f$i]overlay=0:0:enable='between(t,$st,$en)'[v$((i+1))]"
done
args+=(-stream_loop -1 -i ../assets/music.wav)
ffmpeg -y -loglevel error "${args[@]}" -filter_complex "$fc;[$((n+1)):a]volume=0.6,afade=t=in:d=1,afade=t=out:st=$(python3 -c "print($T-1.5)"):d=1.5[a]" -map "[v$n]" -map "[a]" -t $T -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $O/$N.mp4
echo done $O/$N.mp4 $T
