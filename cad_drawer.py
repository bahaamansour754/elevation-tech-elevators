import os
from datetime import datetime
from reportlab.lib import colors

def dim_h(c, x1, x2, y, txt, col="#0f172a", above=True, fs=5.4, ext_y=None):
    if abs(x2 - x1) < 2:
        return
    c.saveState()
    if ext_y is not None:
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.35)
        c.line(x1, ext_y, x1, y + (2.5 if above else -2.5))
        c.line(x2, ext_y, x2, y + (2.5 if above else -2.5))
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.6)
    c.line(x1, y, x2, y)
    c.line(x1 - 1.8, y - 1.8, x1 + 1.8, y + 1.8)
    c.line(x2 - 1.8, y - 1.8, x2 + 1.8, y + 1.8)
    c.line(x1, y - 3, x1, y + 3)
    c.line(x2, y - 3, x2, y + 3)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString((x1 + x2) / 2.0, y + (2.6 if above else -7.2), str(txt))
    c.restoreState()

def dim_v(c, y1, y2, x, txt, col="#0f172a", left=True, fs=5.4, ext_x=None):
    if abs(y2 - y1) < 2:
        return
    c.saveState()
    if ext_x is not None:
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.35)
        c.line(ext_x, y1, x + (-2.5 if left else 2.5), y1)
        c.line(ext_x, y2, x + (-2.5 if left else 2.5), y2)
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.6)
    c.line(x, y1, x, y2)
    c.line(x - 1.8, y1 - 1.8, x + 1.8, y1 + 1.8)
    c.line(x - 1.8, y2 - 1.8, x + 1.8, y2 + 1.8)
    c.line(x - 3, y1, x + 3, y1)
    c.line(x - 3, y2, x + 3, y2)
    c.translate(x + (-3.8 if left else 7.2), (y1 + y2) / 2.0)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString(0, 0, str(txt))
    c.restoreState()

def draw_t_rail_icon(c, cx, cy, scale=1.0, angle=0):
    c.saveState()
    c.translate(cx, cy)
    c.rotate(angle)
    c.scale(scale, scale)
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.5)
    p = c.beginPath()
    p.moveTo(-7, 0)
    p.lineTo(7, 0)
    p.lineTo(7, 2.2)
    p.lineTo(1.6, 2.8)
    p.lineTo(1.6, 11)
    p.lineTo(-1.6, 11)
    p.lineTo(-1.6, 2.8)
    p.lineTo(-7, 2.2)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.restoreState()

def draw_cad_grid_border(c, lw, lh, scheme_name):
    x0, y0, w, h = 18, 22, lw - 36, lh - 38
    m = 13
    c.saveState()
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.1)
    c.rect(x0, y0, w, h)
    c.setLineWidth(0.7)
    c.rect(x0 + m, y0 + m, w - 2 * m, h - 2 * m)

    cols = ["A", "B", "C", "D", "E", "F", "G"]
    cw = (w - 2 * m) / len(cols)
    c.setFont("Helvetica-Bold", 6.5)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    for i, ch in enumerate(cols):
        gx = x0 + m + i * cw
        if i > 0:
            c.line(gx, y0, gx, y0 + m)
            c.line(gx, y0 + h - m, gx, y0 + h)
        c.drawCentredString(gx + cw / 2.0, y0 + 4, ch)
        c.drawCentredString(gx + cw / 2.0, y0 + h - m + 4, ch)

    rows = ["1", "2", "3", "4", "5"]
    rh = (h - 2 * m) / len(rows)
    for j, num in enumerate(rows):
        gy = y0 + m + j * rh
        if j > 0:
            c.line(x0, gy, x0 + m, gy)
            c.line(x0 + w - m, gy, x0 + w, gy)
        c.drawCentredString(x0 + m / 2.0, gy + rh / 2.0 - 2.5, num)
        c.drawCentredString(x0 + w - m / 2.0, gy + rh / 2.0 - 2.5, num)

    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 5.2)
    c.drawString(x0, 12, "THIS DRAWING AND DESIGN IS THE PROPERTY OF ELEVATION TECH CO. AND MUST NOT BE COPIED WITHOUT WRITTEN PERMISSION.")
    c.drawRightString(x0 + w, 12, f"C:\\ELEVATION_TECH\\WORKING_PLANS\\{datetime.now().year}\\{scheme_name}.dwg")
    c.restoreState()
    return x0 + m, y0 + m, w - 2 * m, h - 2 * m
  
