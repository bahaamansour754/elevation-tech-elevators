import os
import urllib.request
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_AR = True
except Exception:
    HAS_AR = False

_FONT_READY = False
AR_FONT_NAME = "AmiriAr"

def ensure_arabic_font() -> str:
    global _FONT_READY
    if _FONT_READY:
        return AR_FONT_NAME
    candidates = [
        "/usr/share/fonts/truetype/amiri/Amiri-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                pdfmetrics.registerFont(TTFont(AR_FONT_NAME, fp))
                _FONT_READY = True
                return AR_FONT_NAME
            except Exception:
                continue
    return "Helvetica"

def ar(text: str) -> str:
    s = str(text or "")
    if not s:
        return ""
    if not any("\u0600" <= ch <= "\u06FF" for ch in s):
        return s
    if HAS_AR:
        try:
            return get_display(arabic_reshaper.reshape(s))
        except Exception:
            return s
    return s

def draw_bilingual(c, x: float, y: float, text: str, size: float = 6.0, bold: bool = False, align: str = "left"):
    s = str(text or "")
    has_ar = any("\u0600" <= ch <= "\u06FF" for ch in s)
    if has_ar:
        fname = ensure_arabic_font()
        txt = ar(s)
    else:
        fname = "Helvetica-Bold" if bold else "Helvetica"
        txt = s
    c.setFont(fname, size)
    if align == "right":
        c.drawRightString(x, y, txt)
    elif align == "center":
        c.drawCentredString(x, y, txt)
    else:
        c.drawString(x, y, txt)
      
