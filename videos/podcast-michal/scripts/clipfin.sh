#!/bin/bash
cd /tmp/claude-0/s/800369735575/scratchpad/podcast
until [ -f dd/676.wav ] && [ -f dd/796.wav ] && [ -f dd/856.wav ] && [ -f dd/1216.wav ] && [ -f dd/1276.wav ]; do pgrep -f fulld.py >/dev/null || { echo "FULLD DIED"; tail -5 fd.log; exit 1; }; sleep 3; done
v/bin/python -c "
import join,soundfile as sf
for n,a,b in (('1',629.44,683.92),('2',804.04,887.40),('3',1219.16,1312.24)): sf.write(f'clips/a{n}.wav',join.get(a,b),48000,subtype='PCM_24')"
C="agate=threshold=-40dB:ratio=1.8:range=0.2:attack=6:release=180:knee=6,highpass=f=75,acompressor=threshold=-24dB:ratio=1.6:attack=15:release=160:knee=6"
for q in "1 54.48" "2 83.36" "3 93.08"; do set -- $q
I=$(ffmpeg -hide_banner -i clips/a$1.wav -af "$C,ebur128" -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'); G=$(python3 -c "print(-14.5-($I))"); FO=$(python3 -c "print($2-0.12)")
ffmpeg -v error -y -i clips/v$1.mp4 -i clips/a$1.wav -map 0:v -map 1:a -c:v copy -af "$C,volume=${G}dB,aresample=192000,alimiter=limit=0.8:level=0,aresample=48000,afade=t=in:d=0.015,afade=t=out:st=$FO:d=0.12" -c:a aac -b:a 192k -ac 2 -movflags +faststart out/reel-$1.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv out/reel-$1.mp4; ffmpeg -hide_banner -i out/reel-$1.mp4 -af ebur128 -f null - 2>&1 | grep "I:" | tail -1; done
ls -la out/reel*; echo CLIPS DONE
