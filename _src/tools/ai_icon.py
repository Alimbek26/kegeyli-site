# Draws the app icon of the AI check (portal/app/ai-*.png): a chip with a gold tick. Needs cairocffi. Usage: python3 _src/tools/ai_icon.py portal/app
import cairocffi as cairo, math, sys
OUT = sys.argv[1]
C0, C1 = (0x1f, 0x4e, 0x9c), (0x0b, 0x2a, 0x5c)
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
    W = (1, 1, 1); GOLD = (0xfb/255, 0xc4/255, 0x4d/255); DARK = (0x0b/255, 0x2a/255, 0x5c/255)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # the chip: body and pins on four sides
    c.set_source_rgb(*W); c.set_line_width(24); rrect(c, 142, 142, 228, 228, 34); c.stroke()
    c.set_line_width(20)
    for p in (196, 256, 316):
        for a, b in (((p, 142), (p, 92)), ((p, 370), (p, 420)), ((142, p), (92, p)), ((370, p), (420, p))):
            c.move_to(*a); c.line_to(*b); c.stroke()
    # "AI" inside: two short strokes and a dot, drawn, no font needed
    c.set_line_width(22)
    c.move_to(200, 306); c.line_to(232, 206); c.line_to(264, 306); c.stroke()
    c.move_to(212, 270); c.line_to(252, 270); c.stroke()
    c.move_to(306, 206); c.line_to(306, 306); c.stroke()
    # the check is done: gold tick on a dark disc over the corner
    c.arc(372, 372, 84, 0, 2 * math.pi); c.set_source_rgb(*DARK); c.fill()
    c.arc(372, 372, 66, 0, 2 * math.pi); c.set_source_rgb(*GOLD); c.fill()
    c.set_source_rgb(*DARK); c.set_line_width(20); c.move_to(342, 374); c.line_to(364, 396); c.line_to(404, 352); c.stroke()
    s.write_to_png(f'{OUT}/{name}.png')
draw(192, name='ai-icon-192'); draw(512, name='ai-icon-512'); draw(512, True, 'ai-icon-maskable-512'); draw(180, True, 'ai-apple-touch-icon')
