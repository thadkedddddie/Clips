#!/bin/bash
# usage: assemble.sh slug
set -e
SLUG=$1
D=/tmp/$SLUG
cd $D
ls s??.mp4 | sort | sed "s/.*/file '&'/" > list.txt
ffmpeg -v error -y -f concat -i list.txt -c copy v.mp4
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 /home/claude/p1/$SLUG-vo.wav)
ffmpeg -v error -y -i v.mp4 -i /home/claude/p1/$SLUG-vo.wav \
  -f lavfi -i "sine=f=55:d=$DUR" -f lavfi -i "sine=f=82.4:d=$DUR" \
  -filter_complex "[2][3]amix=2,volume=0.05,afade=t=in:d=2,afade=t=out:st=$(echo "$DUR-3"|bc):d=3[bed];[1]apad,loudnorm=I=-15:TP=-1.5[vo];[vo][bed]amix=2:duration=first:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t $DUR -movflags +faststart /home/claude/p1/$SLUG-pt1.mp4
ffprobe -v error -show_entries format=duration,size -of csv /home/claude/p1/$SLUG-pt1.mp4
ffmpeg -v error -y -i /home/claude/p1/$SLUG-pt1.mp4 -vf "fps=1/2.6,scale=216:384,tile=8x3" -frames:v 1 $D/final.jpg
