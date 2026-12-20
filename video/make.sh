set -e
cd /tmp/ag
V=$HOME/workspace/iris5/app/public/broadcast.mp4
card(){ ffmpeg -v error -y -loop 1 -t $2 -i $1.png -f lavfi -t $2 -i anullsrc=cl=stereo:r=48000 -vf "fps=30,fade=t=in:st=0:d=0.3,fade=t=out:st=$(awk "BEGIN{print $2-0.3}"):d=0.3,format=yuv420p" -c:v libx264 -crf 19 -preset medium -c:a aac -b:a 128k -shortest seg_$1.mp4; }
part(){ # name start dur filter-overlays inputs...
 name=$1; start=$2; dur=$3; shift 3
 inputs=""; fc="[1:v]scale=636:520,fps=30[vid];[0:v][vid]overlay=60:76[b0]"; i=2; prev=b0; n=0
 while [ $# -gt 0 ]; do inputs="$inputs -i $1.png"; fc="$fc;[$prev][$i:v]overlay=0:0:enable='$2'[b$((n+1))]"; prev=b$((n+1)); i=$((i+1)); n=$((n+1)); shift 2; done
 fc="$fc;[$prev]format=yuv420p[v]"
 ffmpeg -v error -y -loop 1 -t $dur -i stage.png -ss $start -t $dur -i $V $inputs -filter_complex "$fc" -map "[v]" -map 1:a -c:v libx264 -crf 19 -preset medium -r 30 -c:a aac -b:a 128k -ar 48000 -ac 2 -t $dur seg_$name.mp4
}
card 01_title 4
card 02_problem 6
part pA 0 5.5 ov_vis "lt(t,0.52)+gt(t,4.2)" ov_c1 "between(t,0.52,4.2)"
part pB 9.8 5.7 ov_vis "lt(t,0.7)" ov_gone "between(t,0.7,1.35)+gt(t,4.71)" ov_c2 "between(t,1.35,4.71)"
part pC 17.2 1.8 ov_gone "lt(t,0.8)" ov_back "gte(t,0.8)"
part pD 21.6 5.6 ov_back "lt(t,0.53)+gt(t,4.92)" ov_c3 "between(t,0.53,4.92)"
card 04_timeline_a 4
card 05_timeline_b 6
card 06_missing 7
card 07_how 10
card 08_human 7
card 09_real 8
card 10_limits 7
card 11_close 5
printf "file 'seg_%s.mp4'\n" 01_title 02_problem pA pB pC pD 04_timeline_a 05_timeline_b 06_missing 07_how 08_human 09_real 10_limits 11_close > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy -movflags +faststart $HOME/workspace/iris5/video/accessgap-demo.mp4
