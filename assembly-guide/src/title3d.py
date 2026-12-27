"""Adds the title strip to the raw 3D renders (out/*.raw.png) made by shoot.js."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]
FB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"; FR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
ft, fl = ImageFont.truetype(FB, 34), ImageFont.truetype(FR, 22)
T = {"s-board-front": ("The soldered board, front", "Drawn from the board file with simple blocks for parts. No tracks or lettering.", False),
     "s-board-back": ("The soldered board, back", "Sockets, XIAO, expander chip, battery socket, power switch, jacks and optocoupler.", False),
     "09-inserts": ("Step 9: five threaded inserts into the tray posts", "Four corner posts and the centre post.", True),
     "10-plate-bezel": ("Step 10: display bezel, then top plate", "The bezel sits over the display; the plate comes down over it and traps its lip.", True),
     "11-switches": ("Step 11: fifteen switches through the plate into the sockets", "The switches clip into the plate and hold plate and board together.", True),
     "12-battery": ("Step 12: battery in its pocket, foam pad on top", "Battery lead leaves at the left end, towards the centre post.", True),
     "13-close": ("Step 13: board into the tray, five M2 x 8 screws", "Rear edge first, so the jack noses and USB-C drop into their notches.", True),
     "14-caps-knob": ("Step 14: keycaps and knob", "Legends as printed. The knob is held by a set screw (2 mm hex key).", True),
     "15-feet": ("Step 14: four rubber feet underneath", "8 mm feet in the 8.5 mm recesses.", True),
     "16-done-front": ("Finished", "", False),
     "16-done-rear": ("Finished, rear", "Left to right from behind: MIDI IN, MIDI OUT, power switch, USB-C.", False)}
for k, (title, sub, leg) in T.items():
    im = Image.open(f"{OUT}/{k}.raw.png").convert("RGB")
    im = im.resize((1704, round(im.height * 1704 / im.width)), Image.LANCZOS)
    c = Image.new("RGB", (1704, im.height + 96), (244, 244, 240)); c.paste(im, (0, 96))
    d = ImageDraw.Draw(c); d.text((36, 14), title, font=ft, fill=(24, 26, 28)); d.text((36, 60), sub, font=fl, fill=(70, 72, 78))
    if leg:
        txt = "added in this step"; tw = d.textlength(txt, font=fl); x = 1704 - 36 - tw
        d.text((x, 20), txt, font=fl, fill=(24, 26, 28)); d.rounded_rectangle((x - 44, 22, x - 12, 44), 4, fill=(18, 180, 255))
    c.save(f"{OUT}/{k}.png", optimize=True); os.remove(f"{OUT}/{k}.raw.png")
