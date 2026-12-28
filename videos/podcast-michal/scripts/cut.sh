#!/bin/bash
# usage: cut.sh END_SEC GAIN_AUDIO.wav OUT.mp4 CRF PRESET   (hook 629.44-650.24, then episode from 199.80 to END)
HS=629.44; HD=20.80; ES=199.80; ED=$(python3 -c "print(round($1-199.80,2))")
ffmpeg -v error -stats -y -ss $HS -t $HD -i src.mp4 -ss $ES -t $ED -i src.mp4 -ss $HS -t $HD -i $2 -ss $ES -t $ED -i $2 -filter_complex \
"[0:v]setpts=PTS-STARTPTS,fade=t=out:st=20.4:d=0.4[v0];[1:v]setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.16[v1];\
[2:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st=20.5:d=0.3[a0];[3:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st=$(python3 -c "print($ED-0.3)"):d=0.3[a1];\
[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf $4 -preset $5 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart $3
