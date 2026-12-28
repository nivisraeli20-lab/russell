#!/bin/bash
cd /tmp/claude-0/s/800369735575/scratchpad/podcast
pkill -STOP -f "bin/python fulld.py"; pkill -CONT -f "video_only.mp4"
while pgrep -x ffmpeg -a | grep -q video_only.mp4; do sleep 3; done
echo "VIDEO: $(ffprobe -v error -show_entries stream=duration,nb_frames -of csv video_only.mp4)"
pkill -CONT -f "bin/python fulld.py"
until grep -q "DEREV DONE" fd.log; do pgrep -f "bin/python fulld.py" >/dev/null || { echo DIED; tail -3 fd.log; exit 1; }; sleep 5; done
v/bin/python final.py || exit 1
C="agate=threshold=-40dB:ratio=1.8:range=0.2:attack=6:release=180:knee=6,highpass=f=75,acompressor=threshold=-24dB:ratio=1.6:attack=15:release=160:knee=6"
ffmpeg -v error -y -i video_only.mp4 -i final_raw.wav -map 0:v -map 1:a -c:v copy -af "$C,volume=15.5dB,aresample=192000,alimiter=limit=0.8:level=0,aresample=48000" -c:a aac -b:a 192k -ac 2 -movflags +faststart out/podcast-full.mp4
ffprobe -v error -show_entries stream=codec_type,duration -show_entries format=size -of csv out/podcast-full.mp4
ffmpeg -hide_banner -i out/podcast-full.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3; echo FULL DONE
