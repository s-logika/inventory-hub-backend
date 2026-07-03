from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors

W, H = landscape(A4)   # 841.89 x 595.27

# ── Constants ──────────────────────────────────────────────────────────────
ENTITY_W  = 170
ROW_H     = 15
HEADER_H  = 26
DIAM_S    = 18          # half-height of diamond
DIAM_HW   = int(18 * 1.8)  # half-width = 32

LEFT_X    = 50
RIGHT_X   = int(W) - ENTITY_W - 50   # 621
LEFT_CX   = LEFT_X  + ENTITY_W // 2  # 135
RIGHT_CX  = RIGHT_X + ENTITY_W // 2  # 706

# Entity attribute counts → heights
def entity_h(n): return HEADER_H + n * ROW_H

STAFF_H   = entity_h(5)   # 101
PRODUCT_H = entity_h(9)   # 161
SALE_H    = entity_h(4)   # 86
SI_H      = entity_h(5)   # 101

# Vertical layout: top row at 520, bottom row with 100-px gap below tallest top entity
TOP_Y    = 520
BOTTOM_Y = TOP_Y - PRODUCT_H - 100   # 520-161-100 = 259

STAFF_TOP   = TOP_Y;    STAFF_BOT   = STAFF_TOP   - STAFF_H    # 419
PRODUCT_TOP = TOP_Y;    PRODUCT_BOT = PRODUCT_TOP - PRODUCT_H  # 359
SALE_TOP    = BOTTOM_Y; SALE_BOT    = SALE_TOP    - SALE_H     # 173
SI_TOP      = BOTTOM_Y; SI_BOT      = SI_TOP      - SI_H       # 158

SALE_CY = SALE_TOP - SALE_H  // 2   # 216
SI_CY   = SI_TOP   - SI_H   // 2   # 209 (101//2 = 50)

# Diamond centres
REC_CX  = LEFT_CX
REC_CY  = (STAFF_BOT + SALE_TOP) // 2          # (419+259)//2 = 339

INC_CX  = RIGHT_CX
INC_CY  = (PRODUCT_BOT + SI_TOP) // 2          # (359+259)//2 = 309

CONT_CX = (LEFT_X + ENTITY_W + RIGHT_X) // 2  # (220+621)//2 = 420
CONT_CY = (SALE_CY + SI_CY) // 2              # (216+209)//2 = 212

# Legend/correction area sits below SI_BOT (158) – leave 18-px margin
BOTTOM_AREA_TOP = SI_BOT - 18   # 140


# ── Drawing helpers ────────────────────────────────────────────────────────
def draw_entity(c, x, y_top, title, attrs):
    h = entity_h(len(attrs))
    # attribute background
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#1e3a5f"))
    c.setLineWidth(1.2)
    c.rect(x, y_top - h, ENTITY_W, h - HEADER_H, fill=1, stroke=0)
    # header
    c.setFillColor(colors.HexColor("#1e40af"))
    c.rect(x, y_top - HEADER_H, ENTITY_W, HEADER_H, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(x + ENTITY_W / 2, y_top - HEADER_H + 8, title)
    # outer border (drawn last so it's on top)
    c.setFillColor(colors.transparent)
    c.setStrokeColor(colors.HexColor("#1e3a5f"))
    c.setLineWidth(1.2)
    c.rect(x, y_top - h, ENTITY_W, h, fill=0, stroke=1)
    # divider under header
    c.setStrokeColor(colors.HexColor("#1e3a5f"))
    c.setLineWidth(0.8)
    c.line(x, y_top - HEADER_H, x + ENTITY_W, y_top - HEADER_H)
    # attributes
    for i, attr in enumerate(attrs):
        ay = y_top - HEADER_H - (i + 1) * ROW_H + 4
        is_pk = "(PK)" in attr
        is_fk = "(FK)" in attr
        if is_pk:
            c.setFillColor(colors.HexColor("#1e40af"))
            c.setFont("Helvetica-Bold", 8)
        elif is_fk:
            c.setFillColor(colors.HexColor("#64748b"))
            c.setFont("Helvetica-Oblique", 8)
        else:
            c.setFillColor(colors.HexColor("#334155"))
            c.setFont("Helvetica", 8)
        c.drawString(x + 10, ay, attr)
        # thin row separator
        if i < len(attrs) - 1:
            c.setStrokeColor(colors.HexColor("#e2e8f0"))
            c.setLineWidth(0.3)
            c.line(x + 6, y_top - HEADER_H - (i + 1) * ROW_H,
                   x + ENTITY_W - 6, y_top - HEADER_H - (i + 1) * ROW_H)


def draw_diamond(c, cx, cy, label):
    pts = [cx, cy + DIAM_S, cx + DIAM_HW, cy, cx, cy - DIAM_S, cx - DIAM_HW, cy]
    c.setFillColor(colors.HexColor("#fef3c7"))
    c.setStrokeColor(colors.HexColor("#b45309"))
    c.setLineWidth(1.2)
    p = c.beginPath()
    p.moveTo(pts[0], pts[1])
    for i in range(2, len(pts), 2):
        p.lineTo(pts[i], pts[i + 1])
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#78350f"))
    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(cx, cy - 3, label)


def conn(c, x1, y1, x2, y2):
    c.setStrokeColor(colors.HexColor("#475569"))
    c.setLineWidth(0.9)
    c.line(x1, y1, x2, y2)


def cardinality(c, x, y, label, align="l"):
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(colors.HexColor("#1e40af"))
    if align == "r":
        c.drawRightString(x, y, label)
    else:
        c.drawString(x, y, label)


# ── Canvas ─────────────────────────────────────────────────────────────────
c = canvas.Canvas("ER_Diagram.pdf", pagesize=landscape(A4))

# background
c.setFillColor(colors.HexColor("#f1f5f9"))
c.rect(0, 0, W, H, fill=1, stroke=0)

# title
c.setFont("Helvetica-Bold", 17)
c.setFillColor(colors.HexColor("#0f172a"))
c.drawCentredString(W / 2, H - 34, "InventoryHub — Corrected ER Diagram")
c.setFont("Helvetica", 9)
c.setFillColor(colors.HexColor("#64748b"))
c.drawCentredString(W / 2, H - 50, "Entities: Staff  ·  Product  ·  Sale  ·  SaleItem")
c.setStrokeColor(colors.HexColor("#cbd5e1"))
c.setLineWidth(0.5)
c.line(40, H - 60, W - 40, H - 60)   # separator at y=535

# ── Entities ───────────────────────────────────────────────────────────────
draw_entity(c, LEFT_X,  STAFF_TOP,   "Staff",
            ["id (PK)", "email", "password", "role", "created_at"])

draw_entity(c, RIGHT_X, PRODUCT_TOP, "Product",
            ["id (PK)", "name", "sku", "price", "quantity",
             "category", "manufacturer", "low_stock_threshold", "created_at"])

draw_entity(c, LEFT_X,  SALE_TOP,    "Sale",
            ["id (PK)", "staff_id (FK)", "total_amount", "created_at"])

draw_entity(c, RIGHT_X, SI_TOP,      "SaleItem",
            ["id (PK)", "sale_id (FK)", "product_id (FK)", "quantity", "unit_price"])

# ── Relationship 1: Staff (1) ──Records──► (M) Sale ───────────────────────
conn(c, LEFT_CX, STAFF_BOT, LEFT_CX, REC_CY + DIAM_S)
draw_diamond(c, REC_CX, REC_CY, "Records")
conn(c, LEFT_CX, REC_CY - DIAM_S, LEFT_CX, SALE_TOP)
cardinality(c, LEFT_CX + 6, STAFF_BOT - 17, "1")
cardinality(c, LEFT_CX + 6, SALE_TOP  +  5, "M")

# ── Relationship 2: Sale (1) ──Contains──► (M) SaleItem ───────────────────
SALE_RIGHT = LEFT_X + ENTITY_W    # 220
conn(c, SALE_RIGHT, SALE_CY, CONT_CX - DIAM_HW, CONT_CY)
draw_diamond(c, CONT_CX, CONT_CY, "Contains")
conn(c, CONT_CX + DIAM_HW, CONT_CY, RIGHT_X, SI_CY)
cardinality(c, SALE_RIGHT + 6,  SALE_CY + 4, "1")
cardinality(c, RIGHT_X    - 6,  SI_CY   + 4, "M", align="r")

# ── Relationship 3: Product (1) ──Included in──► (M) SaleItem ─────────────
conn(c, RIGHT_CX, PRODUCT_BOT, RIGHT_CX, INC_CY + DIAM_S)
draw_diamond(c, INC_CX, INC_CY, "Included in")
conn(c, RIGHT_CX, INC_CY - DIAM_S, RIGHT_CX, SI_TOP)
cardinality(c, RIGHT_CX + 6, PRODUCT_BOT - 17, "1")
cardinality(c, RIGHT_CX + 6, SI_TOP      +  5, "M")

# ── Legend (bottom-left, below Sale entity) ────────────────────────────────
LX = LEFT_X
LY = BOTTOM_AREA_TOP   # 140

c.setFont("Helvetica-Bold", 9)
c.setFillColor(colors.HexColor("#0f172a"))
c.drawString(LX, LY, "Legend")

c.setFillColor(colors.HexColor("#1e40af"))
c.rect(LX, LY - 20, 11, 11, fill=1, stroke=0)
c.setFont("Helvetica", 8)
c.setFillColor(colors.HexColor("#334155"))
c.drawString(LX + 16, LY - 12, "Entity name")

c.setFillColor(colors.HexColor("#f8fafc"))
c.setStrokeColor(colors.HexColor("#1e3a5f"))
c.setLineWidth(0.7)
c.rect(LX, LY - 36, 11, 11, fill=1, stroke=1)
c.setFont("Helvetica", 8)
c.setFillColor(colors.HexColor("#334155"))
c.drawString(LX + 16, LY - 28, "Attribute")

c.setFont("Helvetica-Bold", 8)
c.setFillColor(colors.HexColor("#1e40af"))
c.drawString(LX, LY - 50, "Bold")
c.setFont("Helvetica", 8)
c.setFillColor(colors.HexColor("#334155"))
c.drawString(LX + 26, LY - 50, "= Primary Key (PK)")

c.setFont("Helvetica-Oblique", 8)
c.setFillColor(colors.HexColor("#64748b"))
c.drawString(LX, LY - 64, "Italic")
c.setFont("Helvetica", 8)
c.setFillColor(colors.HexColor("#334155"))
c.drawString(LX + 26, LY - 64, "= Foreign Key (FK)")

# ── Corrections (bottom-right, clear of all entities) ─────────────────────
CX = 300   # starts well to the right of Sale entity (right edge 220)
CY = BOTTOM_AREA_TOP   # 140  (same baseline, below SI_BOT=158)

c.setFont("Helvetica-Bold", 9)
c.setFillColor(colors.HexColor("#0f172a"))
c.drawString(CX, CY, "Corrections from original ER diagram:")

notes = [
    "'Export' attribute removed from Product (unclear / likely a mistake)",
    "'Manufacture' corrected to 'manufacturer'",
    "Added 'sku', 'category', 'low_stock_threshold' attributes to Product",
    "'Admin' entity removed — replaced by 'role' field on Staff",
    "Added 'Sale' entity (id, staff_id FK, total_amount, created_at)",
    "Added 'SaleItem' entity to support multi-product sales",
]

c.setFont("Helvetica", 8)
c.setFillColor(colors.HexColor("#475569"))
for i, note in enumerate(notes):
    c.drawString(CX + 8, CY - 15 - i * 13, f"•  {note}")

# footer
c.setFont("Helvetica", 7)
c.setFillColor(colors.HexColor("#94a3b8"))

c.save()
print("ER_Diagram.pdf generated.")
