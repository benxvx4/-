# Mix narration clips narration/NN.(mp3|wav) at the times in narration/lines.json, ducking the music under the voice.
import json, glob, subprocess, sys
lines = json.load(open('narration/lines.json'))
ins, parts = ['-i', 'video_noaudio.mp4', '-i', 'music.wav'], []
for n, t, mx, _ in lines:
    f = (glob.glob(f'narration/{n:02d}.*') or [None])[0]
    if not f: continue
    ins += ['-i', f]; k = len(ins) // 2 - 1
    parts.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t*1000)}|{int(t*1000)}[n{k}]')
if not parts: sys.exit('no narration clips found')
labels = ''.join(p[p.rindex('['):] for p in parts)
fc = ';'.join(parts) + f';{labels}amix=inputs={len(parts)}:normalize=0,volume=1.6,apad,asplit[v1][v2];' \
     '[1:a]aresample=48000[m];[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=450[md];' \
     '[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]'
out = sys.argv[1] if len(sys.argv) > 1 else 'hativat-haneurim-narrated.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
print('wrote', out)
