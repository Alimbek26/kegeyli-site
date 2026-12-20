# Draws the app icon of the parents' page (portal/app/par-*.png): a grown-up and a child with a gold star. Needs cairocffi.
# Usage: python3 _src/tools/par_icon.py portal/app
import cairocffi as cairo, math, sys
OUT = sys.argv[1]
C0, C1 = (0x1b, 0x2a, 0x36), (0x0e, 0x1b, 0x24)   # navy of the portal
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def person(c, x, y, s):
    c.new_sub_path(); c.arc(x, y, 40*s, 0, 2*math.pi); c.fill()
    c.move_to(x-78*s, y+150*s); c.curve_to(x-78*s, y+60*s, x+78*s, y+60*s, x+78*s, y+150*s); c.close_path(); c.fill()
def star(c, x, y, r):
    for i in range(10):
        a = -math.pi/2 + i*math.pi/5; rr = r if i % 2 == 0 else r*0.45
        (c.move_to if i == 0 else c.line_to)(x + rr*math.cos(a), y + rr*math.sin(a))
    c.close_path(); c.fill()
def draw(size, maskable=False, name='icon'):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size); c = cairo.Context(s); c.scale(size/512, size/512)
    g = cairo.LinearGradient(0, 0, 512, 512); g.add_color_stop_rgb(0, *[v/255 for v in C0]); g.add_color_stop_rgb(1, *[v/255 for v in C1])
    if maskable: c.rectangle(0, 0, 512, 512)
    else: rrect(c, 0, 0, 512, 512, 112)
    c.set_source(g); c.fill()
    k = 0.78 if maskable else 1.0
    c.translate(256, 256); c.scale(k, k); c.translate(-256, -256)
    c.set_source_rgb(1, 1, 1); person(c, 200, 170, 1.3)
    c.set_source_rgb(0xf2/255, 0xb2/255, 0x30/255); person(c, 330, 260, 0.85); star(c, 365, 135, 46)
    s.write_to_png(f'{OUT}/{name}.png')
draw(192, name='par-icon-192'); draw(512, name='par-icon-512'); draw(512, True, 'par-icon-maskable-512'); draw(180, True, 'par-apple-touch-icon')
