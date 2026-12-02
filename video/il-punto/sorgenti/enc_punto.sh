set -e
ffmpeg -v error -y -framerate 180 -i punto_frames/%05d.jpg -filter_complex "[0:v]tmix=frames=3:weights='1 1 1',select='eq(mod(n\,3)\,2)',setpts=N/60/TB,format=yuv420p[v]" -map "[v]" -r 60 -c:v libx264 -preset slow -crf 14 -profile:v high -level 5.2 -movflags +faststart punto_v4k.mp4
for m in full sfx; do ffmpeg -v error -y -i punto_v4k.mp4 -i punto_${m}.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart punto_4k_${m}.mp4
ffmpeg -v error -y -i punto_4k_${m}.mp4 -vf "scale=1080:1920:flags=lanczos" -r 60 -c:v libx264 -preset slow -crf 16 -maxrate 25M -bufsize 50M -profile:v high -c:a copy -movflags +faststart punto_1080_${m}.mp4; done
echo ENC_DONE
