#!/usr/bin/env python3
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

source, target = map(Path, sys.argv[1:3])
lines = source.read_text(errors="replace").splitlines()
font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 18)
title_font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 19)
width = 1800
line_h = 27
height = 65 + line_h * max(1, len(lines)) + 30
im = Image.new("RGB", (width, height), "#111827")
d = ImageDraw.Draw(im)
d.rectangle((0,0,width,48), fill="#263348")
d.ellipse((18,16,34,32), fill="#ff5f57"); d.ellipse((44,16,60,32), fill="#febc2e"); d.ellipse((70,16,86,32), fill="#28c840")
d.text((105,13), source.name + " — actual captured output", font=title_font, fill="#d9e2ef")
y=60
for line in lines:
    d.text((20,y), line[:175], font=font, fill="#e5e7eb")
    y += line_h
im.save(target)
print(target)
