#!/usr/bin/env bash
# usage: sheet.sh <video.mp4> <out.jpg>  -> 8 frames side by side, 270px wide each
set -e
V=$1; OUT=$2; T=$(mktemp -d)
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
for i in 0 1 2 3 4 5 6 7; do
  ffmpeg -y -loglevel error -ss "$(python3 -c "print($D*($i+0.5)/8)")" -i "$V" -frames:v 1 -vf scale=270:-2 "$T/f$i.jpg"
done
ffmpeg -y -loglevel error -i "$T/f0.jpg" -i "$T/f1.jpg" -i "$T/f2.jpg" -i "$T/f3.jpg" -i "$T/f4.jpg" -i "$T/f5.jpg" -i "$T/f6.jpg" -i "$T/f7.jpg" -filter_complex hstack=inputs=8 -q:v 4 "$OUT"
