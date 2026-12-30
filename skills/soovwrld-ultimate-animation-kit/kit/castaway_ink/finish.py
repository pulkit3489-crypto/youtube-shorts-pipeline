"""Rendered frames -> video, with the last touch: a soft glow on bright things, light grain, darker corners.

    python finish.py out.mp4 render/final/floor_wide render/final/floor_giant
    python finish.py out.mp4 render/final/floor_wide --sound voice.wav

Needs FFmpeg. Folders are joined in the order you give them. A shot rendered with 'draft'
(every second frame) is played at 12 pictures a second, so its timing stays right.
"""
import glob, os, subprocess, sys

def main(a):
    sound = None
    if '--sound' in a: i = a.index('--sound'); sound = a[i + 1]; a = a[:i] + a[i + 2:]
    out, folders = a[0], a[1:]
    if not folders: sys.exit(__doc__)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-stats']; chain = []
    for i, d in enumerate(folders):
        f = sorted(glob.glob(os.path.join(d, '*.png')))
        if not f: sys.exit(f'No pictures in {d}')
        n = [int(os.path.basename(x)[:-4]) for x in f]; step = n[1] - n[0] if len(n) > 1 else 1
        if n != list(range(n[0], n[-1] + 1, step)): sys.exit(f'{d} has missing frames, render it again (finished frames are skipped)')
        lst = os.path.join(d, 'frames.txt'); open(lst, 'w').write(''.join(f"file '{os.path.basename(x)}'\nduration {step / 24}\n" for x in f))
        cmd += ['-f', 'concat', '-safe', '0', '-i', lst]
        chain.append(f'[{i}:v]fps=24,format=gbrp,split[a{i}][b{i}];[b{i}]colorlevels=rimin=.62:gimin=.62:bimin=.62,gblur=sigma=16[g{i}];[a{i}][g{i}]blend=all_mode=screen:all_opacity=.38,setsar=1[v{i}]')
    j = ''.join(f'[v{i}]' for i in range(len(folders)))
    chain.append(f'{j}concat=n={len(folders)}:v=1:a=0,vignette=angle=PI/7,noise=alls=3:allf=t,format=yuv420p[v]')
    if sound: cmd += ['-i', sound]
    cmd += ['-filter_complex', ';'.join(chain), '-map', '[v]'] + (['-map', f'{len(folders)}:a', '-c:a', 'aac', '-b:a', '256k', '-shortest'] if sound else [])
    subprocess.run(cmd + ['-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-movflags', '+faststart', out], check=True); print('Saved', out)

if __name__ == '__main__': main(sys.argv[1:])
