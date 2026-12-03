"""Applies app name, launcher icon and splash screen to the generated Android project."""
import os, re, sys
from PIL import Image, ImageDraw

NAME = 'Butil POSIS'
CREAM = (252, 251, 243, 255)
RES = 'android/app/src/main/res'
logo = Image.open('assets/logo.png').convert('RGBA')

def fit(img, size):
    return img.resize((size, size), Image.LANCZOS)

# --- launcher icons ---
LEGACY = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
ADAPT = {'mdpi': 108, 'hdpi': 162, 'xhdpi': 216, 'xxhdpi': 324, 'xxxhdpi': 432}
for d in LEGACY:
    folder = f'{RES}/mipmap-{d}'
    os.makedirs(folder, exist_ok=True)
    n = LEGACY[d]
    fit(logo, n).save(f'{folder}/ic_launcher.png')
    # round icon: logo on cream circle
    r = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    mask = Image.new('L', (n * 4, n * 4), 0); ImageDraw.Draw(mask).ellipse((0, 0, n * 4 - 1, n * 4 - 1), fill=255)
    mask = mask.resize((n, n), Image.LANCZOS)
    bg = Image.new('RGBA', (n, n), CREAM); inner = fit(logo, int(n * 0.86)); bg.paste(inner, ((n - inner.width) // 2,) * 2, inner)
    r.paste(bg, (0, 0), mask); r.save(f'{folder}/ic_launcher_round.png')
    # adaptive foreground: logo inside the 66% safe zone
    m = ADAPT[d]; fg = Image.new('RGBA', (m, m), (0, 0, 0, 0)); s = fit(logo, int(m * 0.62))
    fg.paste(s, ((m - s.width) // 2,) * 2, s); fg.save(f'{folder}/ic_launcher_foreground.png')

# adaptive icon background colour
for p in (f'{RES}/values/ic_launcher_background.xml',):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#FCFBF3</color>\n</resources>\n')

# --- splash screens: keep each existing splash.png's size, put the logo in the middle ---
count = 0
for root, _, files in os.walk(RES):
    for f in files:
        if f == 'splash.png':
            p = os.path.join(root, f); w, h = Image.open(p).size
            dark = 'night' in root
            bg = Image.new('RGBA', (w, h), (24, 51, 31, 255) if dark else CREAM)
            s = fit(logo, int(min(w, h) * 0.55)); bg.paste(s, ((w - s.width) // 2, (h - s.height) // 2), s)
            bg.convert('RGB').save(p); count += 1
print('splash files updated:', count)

# --- app name ---
p = f'{RES}/values/strings.xml'
x = open(p, encoding='utf8').read()
x = re.sub(r'(<string name="(?:app_name|title_activity_main)">)[^<]*(</string>)', r'\g<1>' + NAME + r'\g<2>', x)
open(p, 'w', encoding='utf8').write(x)
print('app name set to', NAME)
