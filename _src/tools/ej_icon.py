# Draws the app icon of the phone journal (portal/app/ej-*.png): an open register with a gold tick. Needs cairocffi. Usage: python3 _src/tools/ej_icon.py portal/app
import cairocffi as cairo, math, sys
OUT = sys.argv[1]
C0, C1 = (0x12, 0x7c, 0x90), (0x07, 0x45, 0x5c)
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def draw(size, maskable=False, name='icon'):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size); c = cairo.Context(s); c.scale(size/512, size/512)
    g = cairo.LinearGradient(0, 0, 512, 512); g.add_color_stop_rgb(0, *[v/255 for v in C0]); g.add_color_stop_rgb(1, *[v/255 for v in C1])
    if maskable: c.rectangle(0, 0, 512, 512)
    else: rrect(c, 0, 0, 512, 512, 112)
    c.set_source(g); c.fill()
    k = 0.78 if maskable else 1.0            # maskable: keep the drawing inside the safe circle
    c.translate(256, 256); c.scale(k, k); c.translate(-256, -256)
    W = (1, 1, 1); GOLD = (0xfb/255, 0xc4/255, 0x4d/255)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # the register: cover, spine, three lines of pupils
    c.set_source_rgb(*W); c.set_line_width(26); rrect(c, 120, 100, 272, 312, 36); c.stroke()
    c.move_to(186, 100); c.line_to(186, 412); c.stroke()
    c.set_line_width(22)
    for y in (178, 240): c.move_to(238, y); c.line_to(338, y); c.stroke()
    # the grade is in: gold tick on a dark disc over the corner
    c.arc(366, 366, 86, 0, 2 * math.pi); c.set_source_rgb(0x07/255, 0x45/255, 0x5c/255); c.fill()
    c.arc(366, 366, 68, 0, 2 * math.pi); c.set_source_rgb(*GOLD); c.fill()
    c.set_source_rgb(0x07/255, 0x45/255, 0x5c/255); c.set_line_width(20); c.move_to(336, 368); c.line_to(358, 390); c.line_to(398, 346); c.stroke()
    s.write_to_png(f'{OUT}/{name}.png')
draw(192, name='ej-icon-192'); draw(512, name='ej-icon-512'); draw(512, True, 'ej-icon-maskable-512'); draw(180, True, 'ej-apple-touch-icon')
