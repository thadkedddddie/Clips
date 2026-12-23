e=$1; N=$(python3 -c "import json,math;print(math.ceil(json.load(open('$e/timing.json'))['dur']*30))"); H=$((N/2))
node r.mjs $e vid 0 $H $e/a.mp4 & node r.mjs $e vid $H $N $e/b.mp4 & wait
