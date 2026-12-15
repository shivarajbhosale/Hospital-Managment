"""PDF generation for invoices and prescriptions (ReportLab)."""
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from django.conf import settings
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BRAND = colors.HexColor("#0f3d5e")
LIGHT = colors.HexColor("#eef2f6")
_ss = getSampleStyleSheet()
BODY = _ss["BodyText"]
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8, textColor=colors.grey)
TITLE = ParagraphStyle("title", parent=_ss["Title"], textColor=BRAND, fontSize=20, alignment=0, spaceAfter=2)
H2 = ParagraphStyle("h2", parent=_ss["Heading2"], textColor=BRAND, spaceBefore=10, spaceAfter=4)


def _p(text, style=BODY):
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), style)


def _hospital():
    return getattr(settings, "HOSPITAL_NAME", "City General Hospital"), \
           getattr(settings, "HOSPITAL_ADDRESS", "Bengaluru, Karnataka, India")


def _header(doc_title):
    name, address = _hospital()
    return [_p(name, TITLE), _p(address, SMALL), Spacer(1, 6),
            Table([[""]], colWidths=[174 * mm], rowHeights=[2], style=[("BACKGROUND", (0, 0), (-1, -1), BRAND)]),
            Spacer(1, 8), _p(doc_title, H2)]


def _build(story):
    buf = BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                      topMargin=16 * mm, bottomMargin=16 * mm).build(story)
    return buf.getvalue()


def _table(data, widths, header=True):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), BRAND), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                  ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    t.setStyle(TableStyle(style))
    return t


def _age(dob):
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def _person_name(p):
    return f"{p.first_name} {p.last_name}".strip()


def invoice_pdf(inv):
    p = inv.patient
    story = _header(f"INVOICE #{inv.pk}")
    info = [
        ["Billed to", _person_name(p), "Invoice date", inv.issued_at.strftime("%d %b %Y")],
        ["Phone", p.phone, "Status", inv.status],
        ["Patient ID", p.pk, "Paid on", inv.paid_at.strftime("%d %b %Y") if inv.paid_at else "-"],
    ]
    t = Table(info, colWidths=[28 * mm, 60 * mm, 28 * mm, 58 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                           ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                           ("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story += [t, Spacer(1, 12)]

    amount = f"Rs. {inv.amount:,.2f}"
    story.append(_table([["#", "Description", "Amount"], ["1", inv.description, amount]],
                        [14 * mm, 112 * mm, 48 * mm]))
    total = Table([["", "Total", amount]], colWidths=[14 * mm, 112 * mm, 48 * mm])
    total.setStyle(TableStyle([("FONTNAME", (1, 0), (-1, -1), "Helvetica-Bold"), ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                               ("BACKGROUND", (1, 0), (-1, -1), LIGHT), ("TOPPADDING", (0, 0), (-1, -1), 6)]))
    story += [total, Spacer(1, 18)]
    if inv.status == "PAID":
        story.append(_p("PAID - thank you.", H2))
    elif inv.status == "CANCELLED":
        story.append(_p("This invoice has been cancelled.", H2))
    story += [Spacer(1, 30), _p("This is a computer-generated invoice and does not require a signature.", SMALL)]
    return _build(story)


def prescription_pdf(rx):
    p, d = rx.patient, rx.doctor
    doc_name = d.user.get_full_name() or d.user.username
    story = _header("PRESCRIPTION")
    info = [
        ["Patient", _person_name(p), "Date", rx.created_at.strftime("%d %b %Y")],
        ["Age / Sex", f"{_age(p.date_of_birth)} / {p.gender}", "Rx No.", rx.pk],
        ["Phone", p.phone, "Blood group", p.blood_group or "-"],
    ]
    t = Table(info, colWidths=[28 * mm, 60 * mm, 28 * mm, 58 * mm])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                           ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                           ("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story += [t, _p("Diagnosis", H2), _p(rx.diagnosis), _p("Medicines (Rx)", H2)]

    rows = [["#", "Medicine", "Dosage", "Frequency", "Days"]]
    for i, it in enumerate(rx.items.all(), 1):
        rows.append([str(i), _p(it.medicine), _p(it.dosage), _p(it.frequency), str(it.duration_days)])
    story.append(_table(rows, [10 * mm, 62 * mm, 32 * mm, 52 * mm, 18 * mm]))

    if rx.notes:
        story += [_p("Advice / Notes", H2), _p(rx.notes)]
    story += [Spacer(1, 40),
              _p(f"Dr. {doc_name}", ParagraphStyle("sig", parent=BODY, fontName="Helvetica-Bold", alignment=2)),
              _p(f"{d.specialization} | Reg. No. {d.license_number}", ParagraphStyle("sig2", parent=SMALL, alignment=2))]
    return _build(story)
