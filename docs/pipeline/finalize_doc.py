import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
FONT = '/home/claude/font/NotoBengaliBold.ttf'
W, H = 1920, 1080
tl = json.load(open('timeline.json'))
offs, SE, ES, TOT = tl['offs'], tl['speech_end'], tl['end_start'], tl['total']

def F(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)

# ---- audio mix ----
fc = []
for i in range(3):
    fc.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(offs[i]*1000)}|{int(offs[i]*1000)}[v{i}]")
fc.append("[v0][v1][v2]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[voice]")
fc.append("[3:a]aresample=44100,aformat=channel_layouts=stereo[m1]");fc.append("[4:a]aresample=44100,aformat=channel_layouts=stereo[m2]");fc.append("[5:a]aresample=44100,aformat=channel_layouts=stereo[m3]")
fc.append("[m1][m2]acrossfade=d=4[m12]")
fc.append("[m12][m3]acrossfade=d=4[mm]")
L = 150 * 3 - 8
st = L - TOT
fc.append(f"[mm]atrim=start={st:.3f},asetpts=PTS-STARTPTS,volume='if(lt(t,{SE:.2f}),0.13,0.13+0.27*min(1,(t-{SE:.2f})/2.5))':eval=frame,afade=t=out:st={TOT-5:.2f}:d=5[mus]")
fc.append(f"[voice][mus]amix=inputs=2:normalize=0:duration=longest,atrim=0:{TOT:.3f}[a]")
open('amix.txt', 'w').write(';\n'.join(fc))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'audio/v1.mp3', '-i', 'audio/v2.mp3', '-i', 'audio/v3.mp3',
                '-i', 'audio/music.mp3', '-i', 'audio/music.mp3', '-i', 'audio/music.mp3', '-filter_complex_script', 'amix.txt', '-map', '[a]', '-c:a', 'aac', '-b:a', '160k', 'mix.m4a'], check=True)
print('audio ok', flush=True)

# ---- watermark (user-approved script) ----
def watermark(kind, out, s=1.0):
    name = "অজানা রহস্য" if kind == "youtube" else "Fi-rose"
    letter = "অ" if kind == "youtube" else "F"
    ring = (255, 196, 0, 255) if kind == "youtube" else (230, 40, 90, 255)
    f = F(int(40 * s)); fl = F(int(38 * s))
    tw = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textlength(name, font=f)
    d = int(64 * s); pad = int(10 * s)
    Wd = int(d + 14 * s + tw + 26 * s + pad); Hd = d + 2 * pad
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([0, 0, Wd - 1, Hd - 1], radius=Hd // 2, fill=(0, 0, 0, 120))
    g.ellipse([pad, pad, pad + d, pad + d], fill=(15, 15, 25, 230), outline=ring, width=max(3, int(4 * s)))
    lw = g.textlength(letter, font=fl); bb = g.textbbox((0, 0), letter, font=fl)
    g.text((pad + (d - lw) / 2, pad + (d - (bb[3] - bb[1])) / 2 - bb[1]), letter, font=fl, fill=ring)
    bb = g.textbbox((0, 0), name, font=f)
    g.text((pad + d + 14 * s, (Hd - (bb[3] - bb[1])) / 2 - bb[1]), name, font=f, fill=(255, 255, 255, 235), stroke_width=max(1, int(2 * s)), stroke_fill=(0, 0, 0, 200))
    im.save(out); return im.size

def endcard(kind, out):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 150)); g = ImageDraw.Draw(im)
    ring = (255, 196, 0, 255) if kind == 'youtube' else (230, 40, 90, 255)
    letter = 'অ' if kind == 'youtube' else 'F'
    name = 'অজানা রহস্য' if kind == 'youtube' else 'Fi-rose'
    cx, cy, r = W // 2, 330, 110
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(15, 15, 25, 240), outline=ring, width=10)
    fl = F(120); lw = g.textlength(letter, font=fl); bb = g.textbbox((0, 0), letter, font=fl)
    g.text((cx - lw / 2, cy - (bb[3] - bb[1]) / 2 - bb[1]), letter, font=fl, fill=ring)
    fn = F(96); g.text((cx - g.textlength(name, font=fn) / 2, 470), name, font=fn, fill='white', stroke_width=3, stroke_fill='black')
    btn = 'সাবস্ক্রাইব করুন' if kind == 'youtube' else 'পেজটি ফলো করুন'
    col = (220, 20, 30, 255) if kind == 'youtube' else (24, 119, 242, 255)
    fb = F(64); bw = g.textlength(btn, font=fb) + 120
    g.rounded_rectangle([cx - bw / 2, 650, cx + bw / 2, 770], radius=60, fill=col)
    bb = g.textbbox((0, 0), btn, font=fb)
    g.text((cx - (bw - 120) / 2, 710 - (bb[3] - bb[1]) / 2 - bb[1]), btn, font=fb, fill='white')
    sub = 'এমন আরও অজানা রহস্য জানতে সাথে থাকুন'
    fs = F(44); g.text((cx - g.textlength(sub, font=fs) / 2, 830), sub, font=fs, fill=(230, 230, 230, 255))
    im.save(out)

for kind, tag in [('youtube', 'yt'), ('facebook', 'fb')]:
    ww, wh = watermark(kind, f'ov/wm_{tag}.png'); endcard(kind, f'ov/end_{tag}.png')
    fc = (f"[0:v][2:v]overlay={W-40-ww}:32:enable='lt(t,{ES:.2f})'[a];"
          f"[3:v]format=rgba,fade=in:st=0:d=1.5:alpha=1,setpts=PTS+{ES:.3f}/TB[e];"
          f"[a][e]overlay=0:0:eof_action=pass[b];"
          f"[b]fade=out:st={TOT-1.5:.2f}:d=1.5[v]")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'base.mp4', '-i', 'mix.m4a', '-i', f'ov/wm_{tag}.png',
                    '-loop', '1', '-t', f'{TOT-ES:.3f}', '-framerate', '30', '-i', f'ov/end_{tag}.png',
                    '-filter_complex', fc, '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24',
                    '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', '-shortest', f'final_{tag}.mp4'], check=True)
    print('final', tag, flush=True)
