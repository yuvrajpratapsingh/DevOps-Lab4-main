from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                               Preformatted, Image, Table, TableStyle, KeepTogether)

STUDENT = "Yuvraj Pratap Singh"
ROLL_NUMBER = "2301010194"
COURSE = "DevOps and Automation LAB"
COURSE_CODE = "ENSP461"
UNIVERSITY = "K.R. Mangalam University"
LAB = "Lab 4 – Advanced Deployment Strategies & Enterprise DevOps"


def styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle(name="TitleCenter", parent=s["Title"], alignment=TA_CENTER,
                         fontSize=20, leading=25, textColor=colors.HexColor("#17365D")))
    s.add(ParagraphStyle(name="Meta", parent=s["BodyText"], alignment=TA_CENTER,
                         fontSize=10, leading=15))
    s.add(ParagraphStyle(name="H1x", parent=s["Heading1"], fontSize=15, leading=19,
                         spaceBefore=8, textColor=colors.HexColor("#17365D")))
    s.add(ParagraphStyle(name="H2x", parent=s["Heading2"], fontSize=12, leading=15,
                         spaceBefore=6, textColor=colors.HexColor("#315B7D")))
    s.add(ParagraphStyle(name="Bodyx", parent=s["BodyText"], fontSize=9.2, leading=13,
                         spaceAfter=6))
    s.add(ParagraphStyle(name="Small", parent=s["BodyText"], fontSize=7.6, leading=10))
    s.add(ParagraphStyle(name="Caption", parent=s["BodyText"], fontSize=7.5, leading=9,
                         alignment=TA_CENTER, textColor=colors.HexColor("#555555")))
    return s


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#B8C7D9"))
    canvas.line(18*mm, 16*mm, 192*mm, 16*mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(18*mm, 10*mm, LAB)
    canvas.drawRightString(192*mm, 10*mm, f"Page {doc.page}")
    canvas.restoreState()


def document(path, title):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
                             topMargin=17*mm, bottomMargin=21*mm, title=title,
                             author=STUDENT, subject=LAB)


def cover(s, experiment, title, subtitle="Practical Report"):
    return [Spacer(1, 30*mm), Paragraph(f"Experiment {experiment}", s["Meta"]),
            Spacer(1, 6*mm), Paragraph(title, s["TitleCenter"]), Spacer(1, 8*mm),
            Paragraph(subtitle, s["Meta"]), Spacer(1, 30*mm),
            Paragraph(f"<b>Student:</b> {STUDENT}", s["Meta"]),
            Paragraph(f"<b>Roll Number:</b> {ROLL_NUMBER}", s["Meta"]),
            Paragraph(f"<b>Course:</b> {COURSE}", s["Meta"]),
            Paragraph(f"<b>Course Code:</b> {COURSE_CODE}", s["Meta"]),
            Paragraph(f"<b>University:</b> {UNIVERSITY}", s["Meta"]),
            Paragraph(f"<b>Lab:</b> {LAB}", s["Meta"]), PageBreak()]


def heading(s, text, level=1):
    return Paragraph(text, s["H1x" if level == 1 else "H2x"])


def body(s, text):
    return Paragraph(text, s["Bodyx"])


def bullets(s, items):
    return [Paragraph("• " + item, s["Bodyx"]) for item in items]


def code(s, text):
    return Preformatted(text, ParagraphStyle(name="CodeLocal", parent=s["Code"],
        fontName="Courier", fontSize=6.6, leading=8.3, leftIndent=5, rightIndent=5,
        borderColor=colors.HexColor("#CAD5E0"), borderWidth=.5, borderPadding=6,
        backColor=colors.HexColor("#F4F7F9"), spaceBefore=4, spaceAfter=7))


def table(data, widths=None, font=7.5):
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), font),
        ("LEADING", (0,0), (-1,-1), font+2),
        ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#9FB3C8")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F2F5F8")]),
        ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    return t


def build(doc, story):
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
