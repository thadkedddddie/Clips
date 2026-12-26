e=$1; printf "file $e/a.mp4\nfile $e/b.mp4\n" > $e.txt
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i $e.txt -i $e/mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$2"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of csv "$2"
ffmpeg -nostdin -y -loglevel error -i "$2" -vf "fps=1/2.6,scale=200:-1,tile=10x3" -frames:v 1 $e/check.jpg
