# Draws the app icon of the absence desk (portal/app/abs-*.png). Needs cairocffi. Usage: python3 _src/tools/abs_icon.py portal/app
import cairocffi as cairo, math, sys
OUT = sys.argv[1]
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def draw(size, maskable=False, name='icon'):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size); c = cairo.Context(s); c.scale(size/512, size/512)
    g = cairo.LinearGradient(0, 0, 512, 512); g.add_color_stop_rgb(0, 0x12/255, 0x7c/255, 0x90/255); g.add_color_stop_rgb(1, 0x07/255, 0x45/255, 0x5c/255)
    if maskable: c.rectangle(0, 0, 512, 512)
    else: rrect(c, 0, 0, 512, 512, 112)
    c.set_source(g); c.fill()
    k = 0.78 if maskable else 1.0            # maskable: keep the drawing inside the safe circle
    c.translate(256, 256); c.scale(k, k); c.translate(-256, -256)
    W = (1, 1, 1); GOLD = (0xfb/255, 0xc4/255, 0x4d/255)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # calendar body
    c.set_source_rgb(*W); c.set_line_width(26); rrect(c, 112, 132, 288, 268, 40); c.stroke()
    c.move_to(112, 214); c.line_to(400, 214); c.stroke()
    # rings
    c.set_source_rgb(*GOLD); c.set_line_width(26)
    for x in (188, 324): c.move_to(x, 104); c.line_to(x, 160); c.stroke()
    # the cross: a day away
    c.set_line_width(30); c.move_to(212, 264); c.line_to(300, 352); c.stroke(); c.move_to(300, 264); c.line_to(212, 352); c.stroke()
    s.write_to_png(f'{OUT}/{name}.png')
draw(192, name='abs-icon-192'); draw(512, name='abs-icon-512'); draw(512, True, 'abs-icon-maskable-512'); draw(180, True, 'abs-apple-touch-icon')
