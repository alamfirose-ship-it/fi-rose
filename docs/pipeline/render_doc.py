import json, subprocess, os
from PIL import Image, ImageDraw, ImageFont

FONT = '/home/claude/font/NotoBengaliBold.ttf'
W, H, FPS = 1920, 1080, 30
os.makedirs('ov', exist_ok=True); os.makedirs('clips', exist_ok=True)

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())

GAP = 0.8
parts = ['audio/v1.mp3', 'audio/v2.mp3', 'audio/v3.mp3']
ts = json.load(open('transcripts.json'))
offs, t = [], 0.0
for p in parts:
    offs.append(t); t += dur(p) + GAP
speech_end = t - GAP
TAIL = 3.0; END = 8.0
end_start = speech_end + TAIL
TOTAL = end_start + END

NUM = {('উনিশশো', 'ঊনত্রিশ'): '১৯২৯', ('চোদ্দই', 'ফেব্রুয়ারি'): '১৪ ফেব্রুয়ারি', ('আঠারোশো', 'নিরানব্বই'): '১৮৯৯',
       ('সতেরোই', 'জানুয়ারি'): '১৭ জানুয়ারি', ('চোদ্দ', 'বছর'): '১৪ বছর', ('উনিশশো', 'কুড়ি'): '১৯২০',
       ('উনিশশো', 'পঁচিশ'): '১৯২৫', ('ছাব্বিশ', 'বছর'): '২৬ বছর', ('উনিশশো', 'সাতাশ'): '১৯২৭', ('দশ', 'কোটি'): '১০ কোটি',
       ('উনিশশো', 'একত্রিশ'): '১৯৩১', ('এগারো', 'বছরের'): '১১ বছরের', ('উনিশশো', 'চৌত্রিশ'): '১৯৩৪',
       ('উনিশশো', 'ঊনচল্লিশ'): '১৯৩৯', ('উনিশশো', 'সাতচল্লিশ'): '১৯৪৭', ('পঁচিশে', 'জানুয়ারি'): '২৫ জানুয়ারি',
       ('আটচল্লিশ', 'বছর'): '৪৮ বছর'}
PUN = '।,?!'

words = []
for i, tr in enumerate(ts):
    ws = [w for w in tr['words'] if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
    j = 0
    while j < len(ws):
        w = ws[j]; txt = w['text']; s = w['start']; e = w['end']
        if j + 1 < len(ws):
            a = txt.strip(PUN); b = ws[j + 1]['text']; bs = b.rstrip(PUN)
            if (a, bs) in NUM:
                txt = NUM[(a, bs)] + b[len(bs):]; e = ws[j + 1]['end']; j += 1
        words.append({'t': txt, 's': s + offs[i], 'e': e + offs[i], 'part': i})
        j += 1

# phrases
phrases, cur = [], []
for k, w in enumerate(words):
    cur.append(w)
    nxt = words[k + 1] if k + 1 < len(words) else None
    gap = (nxt['s'] - w['e']) if nxt else 9
    if w['t'][-1] in '।?!' or len(cur) >= 7 or (w['t'][-1] == ',' and len(cur) >= 3) or gap > 0.45 or not nxt:
        phrases.append({'t': ' '.join(x['t'] for x in cur), 's': cur[0]['s'], 'e': w['e']}); cur = []
for k, p in enumerate(phrases):
    nx = phrases[k + 1]['s'] if k + 1 < len(phrases) else p['e'] + 0.5
    p['e'] = min(max(p['e'] + 0.25, p['s'] + 0.8), nx - 0.02)

def find(seq, after=0.0):
    seq = seq.split()
    for k in range(len(words) - len(seq) + 1):
        if words[k]['s'] < after: continue
        if all(words[k + m]['t'].strip(PUN).startswith(seq[m]) for m in range(len(seq))):
            return words[k]['s']
    raise SystemExit('anchor not found: ' + ' '.join(seq))

# scenes: (anchor, image)
SC = [(None, '01'), ('সাতজন মানুষকে', '02'), ('পুরো আমেরিকা জানত', '11'), ('১৮৯৯', '03'), ('মাত্র ১৪', '04'),
      ('কৈশোরে', '05'), ('১৯২০ সালে', '06'), ('তখন জনি', '08'), ('গোপন কারখানা', '07'), ('১৯২৫', '02b'),
      ('এরপর কয়েক', '09'), ('১৯২৯ সালে আমেরিকায়', '10'), ('শিকাগোতে কাপোনের', '07b'), ('তারপর এলো', '02'),
      ('প্রমাণ নেই', '11'), ('সরকার দুই', '12'), ('অন্যদিকে নীরবে', '13'), ('অক্টোবরে', '14'),
      ('প্রথমে আটলান্টার', '15'), ('এদিকে তরুণ', '16'), ('জীবনের শেষ', '17'), ('আজও তার', '18')]
times, last = [], 0.0
for a, img in SC:
    tt = 0.0 if a is None else find(a, last)
    times.append((max(0, tt - 0.3) if a else 0.0, img)); last = tt
CH = [('১৮৯৯', 'অধ্যায় ১', 'ব্রুকলিনের রাস্তার ছেলে'), ('১৯২০ সালে', 'অধ্যায় ২', 'মদ নিষিদ্ধ, সোনার খনি খোলা'),
      ('এরপর কয়েক', 'অধ্যায় ৩', 'শিকাগোর মুকুটহীন রাজা'), ('শিকাগোতে কাপোনের', 'অধ্যায় ৪', 'ভালোবাসা দিবসের রক্ত'),
      ('সরকার দুই', 'অধ্যায় ৫', 'বন্দুক নয়, হিসাবের খাতা'), ('প্রথমে আটলান্টার', 'অধ্যায় ৬', 'সমাপ্তি')]
chapters = [(find(a), n, ttl) for a, n, ttl in CH]
json.dump({'phrases': phrases, 'scenes': times, 'chapters': chapters, 'offs': offs, 'speech_end': speech_end,
           'end_start': end_start, 'total': TOTAL}, open('timeline.json', 'w'), ensure_ascii=False, indent=1)
print('total', TOTAL, 'scenes', len(times), 'phrases', len(phrases))

# ---------- overlays ----------
def boxed_text(text, size, path, maxw=1640, fill=(255, 255, 255, 255), box=(0, 0, 0, 150)):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    # wrap
    lines, line = [], ''
    for wd in text.split():
        tst = (line + ' ' + wd).strip()
        if d0.textlength(tst, font=f) > maxw and line: lines.append(line); line = wd
        else: line = tst
    lines.append(line)
    lh = int(size * 1.45); tw = int(max(d0.textlength(l, font=f) for l in lines))
    pw, ph = tw + 60, lh * len(lines) + 30
    im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=18, fill=box)
    for i, l in enumerate(lines):
        lw = g.textlength(l, font=f)
        g.text(((pw - lw) / 2, 15 + i * lh), l, font=f, fill=fill, stroke_width=3, stroke_fill=(0, 0, 0, 230))
    im.save(path); return pw, ph

subs = []
for k, p in enumerate(phrases):
    if p['s'] >= end_start: continue
    pth = f'ov/s{k:03d}.png'; pw, ph = boxed_text(p['t'], 50, pth)
    subs.append((pth, (W - pw) // 2, H - ph - 60, p['s'], p['e']))

chs = []
for k, (tt, n, ttl) in enumerate(chapters):
    f1 = ImageFont.truetype(FONT, 40, layout_engine=ImageFont.Layout.RAQM)
    f2 = ImageFont.truetype(FONT, 72, layout_engine=ImageFont.Layout.RAQM)
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = int(max(d0.textlength(n, font=f1), d0.textlength(ttl, font=f2))) + 120
    im = Image.new('RGBA', (tw, 210), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([0, 0, tw - 1, 209], radius=24, fill=(10, 10, 15, 185), outline=(255, 196, 0, 255), width=4)
    g.text(((tw - g.textlength(n, font=f1)) / 2, 18), n, font=f1, fill=(255, 196, 0, 255))
    g.line([(tw / 2 - 90, 80), (tw / 2 + 90, 80)], fill=(255, 196, 0, 200), width=3)
    g.text(((tw - g.textlength(ttl, font=f2)) / 2, 92), ttl, font=f2, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 220))
    pth = f'ov/ch{k}.png'; im.save(pth)
    chs.append((pth, (W - tw) // 2, 120, tt, tt + 4.0))

# ---------- scene clips ----------
XF = 1.0
bounds = [s for s, _ in times] + [TOTAL]
clips = []
for k, (s, img) in enumerate(times):
    d = bounds[k + 1] - s + (XF if k + 1 < len(times) else 0)
    src = f"img/{img.rstrip('b')}.png"
    out = f'clips/c{k:02d}.mp4'; clips.append((out, d))
    if os.path.exists(out) and abs(dur(out) - d) < 0.1: continue
    n = int(round(d * FPS))
    mode = k % 4
    if mode == 0: z, x, y = "1+0.12*on/%d" % n, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif mode == 1: z, x, y = "1.12-0.12*on/%d" % n, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif mode == 2: z, x, y = "1.12", "(iw-iw/zoom)*on/%d" % n, "ih/2-(ih/zoom/2)"
    else: z, x, y = "1.12", "(iw-iw/zoom)*(1-on/%d)" % n, "ih/2-(ih/zoom/2)"
    if k == len(times) - 1: z, x, y = "1+0.08*on/%d" % n, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    vf = f"scale=3840:2160,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS},format=yuv420p"
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', vf, '-frames:v', str(n),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', out], check=True)
    print('clip', k, round(d, 1), flush=True)

# join with xfade
inp = []; fc = []
for c, d in clips: inp += ['-i', c]
prev = '[0:v]'; acc = clips[0][1]
for k in range(1, len(clips)):
    xd = 1.6 if k >= len(clips) - 3 else XF
    off = acc - XF
    lab = f'[x{k}]'
    fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{lab}")
    prev = lab; acc = off + clips[k][1]
fc.append(f"{prev}trim=0:{TOTAL:.3f},setpts=PTS-STARTPTS[v]")
open('join.txt', 'w').write(';\n'.join(fc))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inp + ['-filter_complex_script', 'join.txt', '-map', '[v]',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', 'joined.mp4'], check=True)
print('joined', dur('joined.mp4'))

# base: subtitles + chapters
ovs = subs + chs
inp = ['-i', 'joined.mp4']
for o in ovs: inp += ['-i', o[0]]
fc = []; prev = '[0:v]'
for k, (p, x, y, s, e) in enumerate(ovs):
    lab = f'[o{k}]'
    fc.append(f"{prev}[{k+1}:v]overlay={x}:{y}:enable='between(t,{s:.2f},{e:.2f})'{lab}"); prev = lab
fc.append(f"{prev}null[v]")
open('base.txt', 'w').write(';\n'.join(fc))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inp + ['-filter_complex_script', 'base.txt', '-map', '[v]',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', 'base.mp4'], check=True)
print('base done')
