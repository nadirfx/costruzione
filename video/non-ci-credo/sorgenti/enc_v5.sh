set -e
ffmpeg -v error -y -framerate 180 -i v5_frames/%05d.jpg -filter_complex "[0:v]tmix=frames=3:weights='1 1 1',select='eq(mod(n\,3)\,2)',setpts=N/60/TB,format=yuv420p[v]" -map "[v]" -r 60 -c:v libx264 -preset slow -crf 13 -maxrate 34M -bufsize 68M -profile:v high -level 5.2 -movflags +faststart v5_v4k.mp4
ffmpeg -v error -y -i v5_v4k.mp4 -i v5/mix_nomusic.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart v5_4k.mp4
ffmpeg -v error -y -i v5_4k.mp4 -vf "scale=1080:1920:flags=lanczos" -r 60 -c:v libx264 -preset slow -crf 16 -maxrate 25M -bufsize 50M -profile:v high -c:a copy -movflags +faststart v5_1080.mp4
echo ENC_DONE
