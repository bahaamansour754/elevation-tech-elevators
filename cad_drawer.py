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
def draw_euf_title_block(c, tx, ty, tw, th, d, p):
    c.saveState()
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.0)
    c.rect(tx, ty, tw, th, fill=1, stroke=1)

def cell(y_top, h_row, lbl, val="", split_x=None, lbl2="", val2=""):
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(0.55)
        c.line(tx, y_top - h_row, tx + tw, y_top - h_row)
        c.setFillColor(colors.HexColor("#334155"))
        c.setFont("Helvetica", 5.2)
        c.drawString(tx + 4, y_top - 7.5, lbl)
        if val != "":
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 6.8)
            c.drawString(tx + 4, y_top - 17.5, str(val))
        if split_x:
            mx = tx + tw * split_x
            c.line(mx, y_top, mx, y_top - h_row)
            c.setFillColor(colors.HexColor("#334155"))
            c.setFont("Helvetica", 5.2)
            c.drawString(mx + 4, y_top - 7.5, lbl2)
        if val2 != "":
                c.setFillColor(colors.HexColor("#0f172a"))
                c.setFont("Helvetica-Bold", 6.8)
                c.drawString(mx + 4, y_top - 17.5, str(val2))

                y = ty + th
                cell(y, 24, "LIFT SCHEME NAME", p["scheme"])
                y -= 24
                cell(y, 22, "CUSTOMER", p["client_en"])
                y -= 22
                cell(y, 23, "Date", datetime.now().strftime("%d/%m/%Y"), 0.38, "PROJECT NAME", p["loc_en"])
                y -= 23
                cell(y, 20, "SHAFT", f"{p['mat_en']} ({p['sw_mm']} x {p['sd_mm']} mm)")
                y -= 20
                cell(y, 20, "ROPING", "2 : 1 (GEARLESS TRACTION)")
                y -= 20
                cell(y, 20, "CAR FRAME", f"CENTER CANTILEVER SLING (DBG {p['car_dbg']})")
                y -= 20
                cell(y, 20, "DOOR TYPE", p["door_en"])
                y -= 20
                cell(y, 20, "DOOR SIZE", f"{p['dop_mm']} W x 2050 H mm (ROUGH {p['rough_w']})")
                y -= 20
                cell(y, 20, "CAR HEIGHT", "2200 mm CLEAR (OUTER 2350 mm)")
                y -= 20
            
                # Rail Profiles Box (Exact EUF style with T-rail cross-sections)
                rh = 44
                c.line(tx, y - rh, tx + tw, y - rh)
                mx = tx + tw * 0.37
                mx2 = tx + tw * 0.74
                c.line(mx, y, mx, y - rh)
                c.line(mx2, y, mx2, y - rh)
                c.setFillColor(colors.HexColor("#334155"))
                c.setFont("Helvetica-Bold", 5.3)
                c.drawString(tx + 4, y - 8, "CAR RAIL")
                c.drawString(mx + 4, y - 8, "CW RAIL")
                c.setFillColor(colors.HexColor("#0f172a"))
                c.setFont("Helvetica-Bold", 6.4)
                c.drawString(tx + 4, y - 38, p["car_rail_dim"])
                c.drawString(mx + 4, y - 38, p["cwt_rail_dim"])
                draw_t_rail_icon(c, tx + (mx - tx) / 2.0, y - 27, scale=1.15, angle=0)
                draw_t_rail_icon(c, mx + (mx2 - mx) / 2.0, y - 27, scale=1.0, angle=0)
                draw_t_rail_icon(c, mx2 + (tx + tw - mx2) / 2.0, y - 26, scale=1.35, angle=0)
                c.setFont("Helvetica", 4.6)
                c.drawCentredString(mx2 + (tx + tw - mx2) / 2.0, y - 38, "ISO 7465")
                y -= rh
            
                cell(y, 21, "PULLY Ø", "320 / 400 mm", 0.45, "CAPACITY", f"{d['load']} KG ({d['prs']}P)")
                y -= 21
                cell(y, 21, "OVER HEAD", f"{p['oh_mm']} mm", 0.45, "PIT", f"{p['pit_mm']} mm")
                y -= 21
                cell(y, 21, "MACHINE TYPE", f"{str(d['m_type']).split()[0].upper()} • {d['speed']} • {p['stops']} STOPS")
                y -= 21
            
                # Logo & Brand Box
                logo_h = y - (ty + 78)
                c.line(tx, ty + 78, tx + tw, ty + 78)
                lg = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
            if lg and logo_h > 30:
                    c.drawImage(lg, tx + tw / 2.0 - 26, ty + 78 + (logo_h - 36) / 2.0, width=52, height=36, preserveAspectRatio=True, mask="auto")
            else:
                    c.setFillColor(colors.HexColor("#1e3a8a"))
                    c.setFont("Helvetica-Bold", 13)
                    c.drawCentredString(tx + tw / 2.0, ty + 78 + logo_h / 2.0 - 4, "ELEVATION TECH")
            
                 y = ty + 78
                cell(y, 24, "Sheet No.", "02 / 03", 0.45, "Ref. Drg. No.", p["ref"])
                y -= 24
                cell(y, 26, "Approved by", "CLIENT / CONSULTANT", 0.48, "Designed by", "ENG. BAHAA MANSOUR")
                y -= 26
                c.setFillColor(colors.HexColor("#0f172a"))
                c.setFont("Helvetica-Bold", 7.4)
                c.drawCentredString(tx + tw / 2.0, ty + 17, "Elevation Tech Elevators Co.")
                c.setFillColor(colors.HexColor("#475569"))
                c.setFont("Helvetica", 5.4)
                c.drawCentredString(tx + tw / 2.0, ty + 9, "Riyadh - Saudi Arabia | ISO 8100-1 / EN 81-20")
                c.drawCentredString(tx + tw / 2.0, ty + 2.5, "Engineering & Installations Department")
                c.restoreState()
def render_euf_cad_page(c, lw, lh, d, p):
            ix, iy, iw, ih = draw_cad_grid_border(c, lw, lh, p["scheme"])
            tb_w = 185
            tb_x = ix + iw - tb_w - 6
            tb_y = iy + 6
            tb_h = ih - 12
            draw_euf_title_block(c, tb_x, tb_y, tb_w, tb_h, d, p)
        
            cad_x, cad_y = ix + 6, iy + 6
            cad_w, cad_h = tb_x - cad_x - 8, ih - 12
        
            sw_mm, sd_mm = p["sw_mm"], p["sd_mm"]
            cw_mm, cd_mm = p["cw_mm"], p["cd_mm"]
            dop_mm, rough_w = p["dop_mm"], p["rough_w"]
            car_cx, rl_mm, rr_mm = p["car_cx"], p["rl_mm"], p["rr_mm"]
            car_dbg, bkt_l, bkt_r = p["car_dbg"], p["bkt_l"], p["bkt_r"]
            jamb_l, jamb_r = p["jamb_l"], p["jamb_r"]
            fgap, rgap, wtk = p["fgap"], p["rgap"], p["wtk"]
            cwt_dbg, cwt_top, cwt_bot, gap_cwt = p["cwt_dbg"], p["cwt_top"], p["cwt_bot"], p["gap_cwt"]
            is_st, is_rr, is_rt = p["is_st"], p["is_rr"], p["is_rt"]
            is_tl, is_sm, is_180 = p["is_tl"], p["is_sm"], p["is_180"]
        
            sc = min((cad_w - 135.0) / max(1, sw_mm), (cad_h - 120.0) / max(1, sd_mm))
            W, D = sw_mm * sc, sd_mm * sc
            ox = cad_x + (cad_w - W) / 2.0 + 12.0
            oy = cad_y + (cad_h - D) / 2.0 + 2.0
            wt = 11 if is_st else 16
        
            # 1. Shaft Structure (Concrete with Gravel Hatch OR Steel Columns)
            c.saveState()
            if is_st:
            c.setFillColor(colors.HexColor("#f1f5f9"))
            c.setStrokeColor(colors.HexColor("#0284c7"))
            c.setLineWidth(1.0)
            c.rect(ox - 5, oy - 5, W + 10, D + 10, fill=1, stroke=1)
            c.setFillColor(colors.white)
            c.rect(ox, oy, W, D, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#1e3a8a"))
            for scx in [ox - wt, ox + W]:
                for scy in [oy - wt, oy + D]:
                    c.rect(scx, scy, wt, wt, fill=1, stroke=1)
                    c.line(scx, scy, scx + wt, scy + wt)
        else:
            c.setFillColor(colors.HexColor("#f8fafc"))
            c.setStrokeColor(colors.HexColor("#0f172a"))
            c.setLineWidth(1.3)
            c.rect(ox - wt, oy - wt, W + 2 * wt, D + 2 * wt, fill=1, stroke=1)
            c.setStrokeColor(colors.HexColor("#334155"))
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setLineWidth(0.5)
            for gx in range(int(ox - wt + 5), int(ox + W + wt - 5), 15):
                for gy in [oy - wt + 5, oy + D + 5]:
                    c.line(gx, gy, gx + 4.5, gy + 5.5)
                    c.line(gx + 4.5, gy + 5.5, gx + 6.5, gy + 1.5)
                    c.line(gx + 6.5, gy + 1.5, gx, gy)
                    c.circle(gx + 10, gy + 4.5, 0.6, fill=1, stroke=0)
            for gy in range(int(oy - wt + 5), int(oy + D + wt - 5), 15):
                for gx in [ox - wt + 5, ox + W + 5]:
                    c.line(gx, gy, gx + 5.5, gy + 4.5)
                    c.line(gx + 5.5, gy + 4.5, gx + 1.5, gy + 6.5)
                    c.line(gx + 1.5, gy + 6.5, gx, gy)
                    c.circle(gx + 4.5, gy + 10, 0.6, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setLineWidth(1.1)
            c.rect(ox, oy, W, D, fill=1, stroke=1)
        c.restoreState()
    
        # 2. Cabin Box + Double-Wall Insulation + Car Sling Frame
        cx = ox + (car_cx - cw_mm / 2.0) * sc
        cy = oy + fgap * sc
        cwp, cdp, dopp = cw_mm * sc, cd_mm * sc, dop_mm * sc
        clx, ry = ox + car_cx * sc, cy + cdp / 2.0
    
        # Car Sling U-Channel Beam (EUF Style)
        c.saveState()
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(0.9)
        c.rect(cx - 7, ry - 6.5, cwp + 14, 13, fill=1, stroke=1)
        c.line(cx - 7, ry - 4.0, cx + cwp + 7, ry - 4.0)
        c.line(cx - 7, ry + 4.0, cx + cwp + 7, ry + 4.0)
    
        # Outer & Inner Cabin Walls
        c.setFillColor(colors.white)
        c.setLineWidth(1.3)
        c.rect(cx, cy, cwp, cdp, fill=1, stroke=1)
        c.setLineWidth(0.65)
        c.rect(cx + 3.8, cy + 3.8, cwp - 7.6, cdp - 7.6, fill=0, stroke=1)
    
        # Centerlines
        c.setStrokeColor(colors.HexColor("#dc2626"))
        c.setLineWidth(0.45)
        c.setDash(6, 3)
        c.line(clx, oy - wt - 6, clx, oy + D + wt + 6)
        c.line(ox - wt - 6, ry, ox + W + wt + 6, ry)
        c.restoreState()
    
        # Internal Cabin Dimensions (Red like EUF)
        dim_h(c, cx + 3.8, cx + cwp - 3.8, cy + cdp * 0.72, f"CW {cw_mm}", "#dc2626", above=True)
        dim_v(c, cy + 3.8, cy + cdp - 3.8, cx + cwp * 0.78, f"CD {cd_mm}", "#dc2626", left=False)
    
        # 3. Car Guide Rails (T-Profile) + Guide Shoes + Wall Brackets & Anchor Plates
        rlx, rrx = ox + rl_mm * sc, ox + rr_mm * sc
        c.saveState()
        # Wall Base Plates & Brackets
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(0.75)
        c.rect(ox, ry - 3.5, max(4, rlx - ox - 3.5), 7, fill=1, stroke=1)
        c.rect(rrx + 3.5, ry - 3.5, max(4, (ox + W) - (rrx + 3.5)), 7, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.rect(ox, ry - 7.5, 2.5, 15, fill=1, stroke=0)
        c.rect(ox + W - 2.5, ry - 7.5, 2.5, 15, fill=1, stroke=0)
    
        # T-Rails Facing Each Other
        draw_t_rail_icon(c, rlx - 3.5, ry, scale=0.85, angle=-90)
        draw_t_rail_icon(c, rrx + 3.5, ry, scale=0.85, angle=90)
    
        # Guide Shoes on Sling
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.rect(rlx + 2, ry - 4.5, 6, 9, fill=1, stroke=1)
        c.rect(rrx - 8, ry - 4.5, 6, 9, fill=1, stroke=1)
        c.restoreState()
    
        # 4. Counterweight Frame, Filler Weights, Guide Rails & Red Traction Ropes
        c.saveState()
        if not is_rr:
            cwtw = 115 * sc
            cwtx = (ox + W - cwtw - 8) if is_rt else (ox + 8)
            cwtcx = cwtx + cwtw / 2.0
            cwth = cwt_dbg * sc
            cy1, cy2 = ry - cwth / 2.0, ry + cwth / 2.0
            shh = 65 * sc
    
            c.setFillColor(colors.white)
            c.setStrokeColor(colors.HexColor("#0f172a"))
            c.setLineWidth(1.1)
            c.rect(cwtx, cy1, cwtw, cwth, fill=1, stroke=1)
            c.setLineWidth(0.65)
            c.rect(cwtx + 2.2, cy1 + shh, cwtw - 4.4, cwth - 2 * shh, fill=0, stroke=1)
            c.line(cwtcx - 1.5, cy1 + shh, cwtcx - 1.5, cy2 - shh)
            c.line(cwtcx + 1.5, cy1 + shh, cwtcx + 1.5, cy2 - shh)
    
            draw_t_rail_icon(c, cwtcx, cy1 - 3.5, scale=0.72, angle=0)
            draw_t_rail_icon(c, cwtcx, cy2 + 3.5, scale=0.72, angle=180)
    
            wx = (ox + W) if is_rt else ox
            for syr, dy in [(cy1, -1), (cy2, 1)]:
                c.setFillColor(colors.HexColor("#cbd5e1"))
                c.rect(min(wx, cwtcx - 4), syr + (3.5 if dy > 0 else -6.5), abs(wx - cwtcx) + 4, 3, fill=1, stroke=1)
    
            # Red Traction Ropes & Diverter Sheave (EUF Style)
            c.setStrokeColor(colors.HexColor("#dc2626"))
            c.setLineWidth(0.7)
            for ro in range(0, 15, 3):
                c.line(cwtcx - 3, ry - 7 + ro, clx, ry - 7 + ro)
            c.setFillColor(colors.white)
            c.circle(clx, ry, 5.5, fill=1, stroke=1)
            c.circle(clx, ry, 2.0, fill=1, stroke=1)
    
            dim_v(c, cy2, oy + D, ox - wt - 10, f"{cwt_top}", "#0f172a", left=True, ext_x=ox)
            dim_v(c, cy2 - shh, cy2, ox - wt - 10, "65", "#0f172a", left=True)
            dim_v(c, cy1 + shh, cy2 - shh, ox - wt - 10, f"CW DBG {cwt_dbg - 130}", "#1e3a8a", left=True)
            dim_v(c, cy1, cy1 + shh, ox - wt - 10, "65", "#0f172a", left=True)
            dim_v(c, oy, cy1, ox - wt - 10, f"{cwt_bot}", "#0f172a", left=True, ext_x=ox)
            dim_v(c, oy, oy + D, ox - wt - 24, f"GAP {max(50, gap_cwt)} mm", "#dc2626", left=True)
        else:
            c.setFillColor(colors.white)
            c.rect(clx - cwp * 0.3, oy + D - 18, cwp * 0.6, 10, fill=1, stroke=1)
        c.restoreState()
    
        # 5. Landing & Car Doors Mechanism (Red Sills & Blue Operator like EUF)
        def draw_door_assembly(dy, is_top=False):
            dx = clx - dopp / 2.0
            yw = dy if is_top else dy - wt
            c.saveState()
            c.setFillColor(colors.white)
            c.rect(dx, yw, dopp, wt, fill=1, stroke=0)
            c.setFillColor(colors.HexColor("#334155"))
            c.rect(dx - 4.5, yw, 4.5, wt, fill=1, stroke=1)
            c.rect(dx + dopp, yw, 4.5, wt, fill=1, stroke=1)
    
            yld = (dy + 1) if is_top else (dy - 6.5)
            c.setFillColor(colors.HexColor("#f59e0b" if is_sm else "#dc2626"))
            c.rect(dx, yld, dopp, 5.0, fill=1, stroke=1)
    
            ycd = (cy + cdp + 1) if is_top else (cy - 6.5)
            pl = (dopp * 0.1) if is_tl else (dopp * 0.28)
            pr = (dopp * 0.45) if is_tl else (dopp * 0.28)
            c.setFillColor(colors.HexColor("#0284c7"))
            c.rect(dx - pl, ycd, dopp + pl + pr, 5.0, fill=1, stroke=1)
            c.restoreState()
    
        draw_door_assembly(oy, False)
        if is_180:
            draw_door_assembly(oy + D, True)
    
        # 6. Complete AutoCAD Dimension Chains
        sxd = clx - dopp / 2.0
        rop = rough_w * sc
        dim_h(c, ox, rlx, oy + D + wt + 10, f"BKT {bkt_l}", "#1e3a8a", above=True, ext_y=oy + D)
        dim_h(c, rlx, rrx, oy + D + wt + 10, f"CAR DBG {car_dbg}", "#1e3a8a", above=True, ext_y=oy + D)
        dim_h(c, rrx, ox + W, oy + D + wt + 10, f"BKT {bkt_r}", "#1e3a8a", above=True, ext_y=oy + D)
        dim_h(c, cx - 2, cx + cwp + 2, oy + D + wt + 23, f"CAR OUTER {cw_mm + 2 * wtk} mm", "#475569", above=True, ext_y=cy + cdp)
        dim_h(c, ox, clx, oy + D + wt + 36, f"CAR CL {int(round(car_cx))} mm", "#0284c7", above=True, ext_y=oy + D)
    
        dim_h(c, ox, sxd, oy - wt - 10, f"{jamb_l}", "#0f172a", above=False, ext_y=oy - wt)
        dim_h(c, sxd, sxd + dopp, oy - wt - 10, f"OPENING {dop_mm}", "#dc2626", above=False)
        dim_h(c, sxd + dopp, ox + W, oy - wt - 10, f"{jamb_r}", "#0f172a", above=False, ext_y=oy - wt)
        dim_h(c, clx - rop / 2.0, clx + rop / 2.0, oy - wt - 23, f"ROUGH OP {rough_w} mm", "#1e3a8a", above=False)
        dim_h(c, ox, ox + W, oy - wt - 36, f"SHAFT WIDTH {sw_mm} mm", "#0284c7", above=False, ext_y=oy - wt)
    
        dim_v(c, oy, cy, ox + W + wt + 10, f"{fgap}", "#475569", left=False, ext_x=ox + W)
        dim_v(c, cy, cy + cdp, ox + W + wt + 10, f"OUTER D {cd_mm + 2 * wtk}", "#0f172a", left=False, ext_x=cx + cwp)
        dim_v(c, cy + cdp, oy + D, ox + W + wt + 10, f"{rgap}", "#475569", left=False, ext_x=ox + W)
        dim_v(c, oy, oy + D, ox + W + wt + 24, f"SHAFT DEPTH {sd_mm} mm", "#0284c7", left=False, ext_x=ox + W)
    
