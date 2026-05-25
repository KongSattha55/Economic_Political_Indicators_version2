from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import PageBreak
from datetime import date

OUTPUT = "data/References_Conferences_Journals.pdf"

# ── Colour palette ──────────────────────────────────────────────
C_DARK   = colors.HexColor("#1B2631")
C_BLUE   = colors.HexColor("#1A5276")
C_LIGHT  = colors.HexColor("#D6EAF8")
C_ACCENT = colors.HexColor("#2E86C1")
C_GREEN  = colors.HexColor("#145A32")
C_GREEN_L= colors.HexColor("#D5F5E3")
C_PURPLE = colors.HexColor("#6E2F8A")
C_PURP_L = colors.HexColor("#E8DAEF")
C_GOLD   = colors.HexColor("#B7770D")
C_GOLD_L = colors.HexColor("#FDEBD0")
C_GRAY   = colors.HexColor("#717D7E")
C_GRAY_L = colors.HexColor("#EAECEE")
C_WHITE  = colors.white

# ── Styles ───────────────────────────────────────────────────────
def make_styles():
    s = getSampleStyleSheet()
    custom = {
        "cover_title": ParagraphStyle("cover_title",
            fontSize=26, leading=32, alignment=TA_CENTER,
            fontName="Helvetica-Bold", textColor=C_WHITE, spaceAfter=8),
        "cover_sub": ParagraphStyle("cover_sub",
            fontSize=13, leading=18, alignment=TA_CENTER,
            fontName="Helvetica", textColor=colors.HexColor("#AED6F1"), spaceAfter=6),
        "cover_meta": ParagraphStyle("cover_meta",
            fontSize=9, leading=13, alignment=TA_CENTER,
            fontName="Helvetica-Oblique", textColor=colors.HexColor("#85C1E9")),
        "section": ParagraphStyle("section",
            fontSize=13, leading=17, fontName="Helvetica-Bold",
            textColor=C_DARK, spaceBefore=14, spaceAfter=6),
        "subsection": ParagraphStyle("subsection",
            fontSize=10, leading=14, fontName="Helvetica-Bold",
            textColor=C_BLUE, spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("body",
            fontSize=9, leading=13, fontName="Helvetica",
            textColor=C_DARK, spaceAfter=4, alignment=TA_JUSTIFY),
        "url": ParagraphStyle("url",
            fontSize=8, leading=11, fontName="Helvetica-Oblique",
            textColor=C_ACCENT, spaceAfter=2),
        "ref_num": ParagraphStyle("ref_num",
            fontSize=8.5, leading=12, fontName="Helvetica-Bold",
            textColor=C_DARK),
        "ref_body": ParagraphStyle("ref_body",
            fontSize=8.5, leading=12, fontName="Helvetica",
            textColor=C_DARK, spaceAfter=6),
        "note": ParagraphStyle("note",
            fontSize=7.5, leading=11, fontName="Helvetica-Oblique",
            textColor=C_GRAY, spaceAfter=4),
        "tag": ParagraphStyle("tag",
            fontSize=7.5, leading=10, fontName="Helvetica-Bold",
            textColor=C_WHITE, alignment=TA_CENTER),
    }
    return custom

# ── Cover page ───────────────────────────────────────────────────
def cover_page(story, styles):
    W, H = A4

    # Dark banner block (simulated with a table)
    banner_data = [[
        Paragraph("Economic &amp; Political Indicators", styles["cover_title"]),
    ]]
    banner = Table(banner_data, colWidths=[W - 3*cm])
    banner.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), C_DARK),
        ("TOPPADDING",    (0,0), (-1,-1), 28),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
        ("LEFTPADDING",   (0,0), (-1,-1), 16),
        ("RIGHTPADDING",  (0,0), (-1,-1), 16),
        ("ROUNDEDCORNERS",(0,0), (-1,-1), [8,8,8,8]),
    ]))
    story.append(Spacer(1, 1.5*cm))
    story.append(banner)
    story.append(Spacer(1, 0.4*cm))

    sub_data = [[
        Paragraph("Conferences &amp; Journals — Source Reference Guide", styles["cover_sub"]),
    ]]
    sub_table = Table(sub_data, colWidths=[W - 3*cm])
    sub_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), C_ACCENT),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
        ("LEFTPADDING",   (0,0), (-1,-1), 16),
        ("RIGHTPADDING",  (0,0), (-1,-1), 16),
    ]))
    story.append(sub_table)
    story.append(Spacer(1, 0.6*cm))

    meta_data = [[
        Paragraph(
            f"Personal Research Project &nbsp;|&nbsp; Version 2 &nbsp;|&nbsp; {date.today().strftime('%B %Y')}",
            styles["cover_meta"]
        ),
    ]]
    meta_table = Table(meta_data, colWidths=[W - 3*cm])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#1F618D")),
        ("TOPPADDING",    (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("LEFTPADDING",   (0,0), (-1,-1), 16),
        ("RIGHTPADDING",  (0,0), (-1,-1), 16),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 1.2*cm))

    # About box
    about_text = (
        "This document compiles academic journals and upcoming conferences relevant to the "
        "Economic &amp; Political Indicators research project. The project merges six major "
        "cross-country datasets — WGI, IMF WEO, V-Dem, Freedom House, Polity5, and UNDP HDI — "
        "covering governance, democracy, and economic development indicators across 300 countries "
        "from 1996 to 2024."
    )
    about_data = [[Paragraph(about_text, styles["body"])]]
    about_table = Table(about_data, colWidths=[W - 3*cm])
    about_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#EBF5FB")),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
        ("LEFTPADDING",   (0,0), (-1,-1), 14),
        ("RIGHTPADDING",  (0,0), (-1,-1), 14),
        ("BOX",           (0,0), (-1,-1), 1, C_ACCENT),
    ]))
    story.append(about_table)
    story.append(Spacer(1, 0.8*cm))

    # Contents preview
    toc = [
        ["Section", "Content"],
        ["1", "Academic Journals"],
        ["2", "Upcoming Conferences 2026"],
        ["3", "Full References"],
    ]
    toc_table = Table(toc, colWidths=[1.5*cm, W - 4.5*cm])
    toc_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), C_DARK),
        ("TEXTCOLOR",     (0,0), (-1,0), C_WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,-1), 9),
        ("ALIGN",         (0,0), (0,-1), "CENTER"),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("GRID",          (0,0), (-1,-1), 0.4, colors.HexColor("#BDC3C7")),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [C_WHITE, C_LIGHT]),
    ]))
    story.append(toc_table)
    story.append(PageBreak())


# ── Section 1 — Journals ─────────────────────────────────────────
journals = [
    {
        "name": "Journal of Political Economy",
        "publisher": "University of Chicago Press",
        "impact": "6.3 (2024 JCR)",
        "rank": "#30 / 617 economics journals",
        "focus": "Monetary theory, fiscal policy, labor economics, development, international trade, institutional economics.",
        "relevance": "High — democracy & economic growth research; landmark papers on institutions and development.",
        "url": "https://www.journals.uchicago.edu/toc/jpe/current",
        "color": C_BLUE, "bg": C_LIGHT,
    },
    {
        "name": "Politics and Governance",
        "publisher": "Cogitatio Press (Open Access)",
        "impact": "—",
        "rank": "Scopus indexed",
        "focus": "Democratization, governance quality, political institutions, public policy.",
        "relevance": "High — directly covers WGI, V-Dem, Freedom House, and Polity5 type indicators.",
        "url": "https://research.com/journal/politics-and-governance",
        "color": C_PURPLE, "bg": C_PURP_L,
    },
    {
        "name": "European Journal of Political Research",
        "publisher": "Wiley / European Consortium for Political Research",
        "impact": "—",
        "rank": "SSCI indexed",
        "focus": "Comparative politics, democracy quality, electoral systems, governance.",
        "relevance": "High — empirical work on democracy indices and quality of government cross-nationally.",
        "url": "https://ejpr.onlinelibrary.wiley.com/",
        "color": C_GREEN, "bg": C_GREEN_L,
    },
    {
        "name": "Studies in Comparative International Development",
        "publisher": "Springer",
        "impact": "—",
        "rank": "SSCI indexed",
        "focus": "Political, economic, social, and environmental change; institutions and income distribution.",
        "relevance": "High — cross-country panel data on political regimes and economic outcomes.",
        "url": "https://link.springer.com/journal/12116",
        "color": C_GOLD, "bg": C_GOLD_L,
    },
    {
        "name": "Journal of Development Studies",
        "publisher": "Taylor & Francis",
        "impact": "—",
        "rank": "SSCI indexed",
        "focus": "Interdisciplinary development economics, policy, governance, and social change.",
        "relevance": "Medium-High — covers IMF/WB economic indicators alongside governance dimensions.",
        "url": "https://www.tandfonline.com/toc/fjds20/current",
        "color": C_GRAY, "bg": C_GRAY_L,
    },
    {
        "name": "Development Policy Review",
        "publisher": "Wiley / Overseas Development Institute",
        "impact": "—",
        "rank": "SSCI indexed",
        "focus": "Poverty reduction, inequality, governance, globalization, sustainable livelihoods.",
        "relevance": "Medium — governance and HDI-type indicators; policy-oriented analysis.",
        "url": "https://onlinelibrary.wiley.com/journal/14677679",
        "color": C_GRAY, "bg": C_GRAY_L,
    },
]

# ── Section 2 — Conferences ──────────────────────────────────────
conferences = [
    {
        "name": "ICDE 2026 — International Conference on Development Economics",
        "date": "July 2–3, 2026",
        "location": "University of Rouen Normandie, France",
        "topics": "Governance, institutions, corruption, economic growth, inequality, trade, poverty, democratization.",
        "relevance": "Best fit — explicitly covers governance indicators, corruption, and cross-country development analysis.",
        "url": "https://icde2026.sciencesconf.org/",
        "color": C_BLUE, "bg": C_LIGHT,
    },
    {
        "name": "Asian Economic Development Conference 2026",
        "date": "TBA 2026",
        "location": "Asia (TBA)",
        "topics": "Governance, institutional quality, private sector development, poverty, inequality, climate, labor.",
        "relevance": "High — governance and institutional quality track maps directly to this project's indicators.",
        "url": "https://www.ssrn.com/index.cfm/en/janda/announcement/?id=17715",
        "color": C_GREEN, "bg": C_GREEN_L,
    },
    {
        "name": "UNU-WIDER Development Conference 2026",
        "date": "March 2026",
        "location": "New Delhi, India",
        "topics": "Multilateralism, South-South trade, energy transition, industrial policy, global debt distress.",
        "relevance": "Medium-High — macroeconomic and governance policy focus at global level.",
        "url": "https://www.wider.unu.edu/events",
        "color": C_PURPLE, "bg": C_PURP_L,
    },
    {
        "name": "SASE Annual Meeting 2026",
        "date": "TBA 2026",
        "location": "Bordeaux, France",
        "topics": "Socio-economics, comparative capitalism, political economy, national and global systems.",
        "relevance": "Medium — political economy of institutions and governance.",
        "url": "https://sase.org/events/2026-bordeaux/",
        "color": C_GOLD, "bg": C_GOLD_L,
    },
    {
        "name": "NBER — Microeconomic Policies and Economic Growth",
        "date": "2026",
        "location": "United States",
        "topics": "Economic policy, institutional drivers of growth, microeconomic foundations of development.",
        "relevance": "Medium — institutional and policy levers connecting to WGI/IMF indicators.",
        "url": "https://www.nber.org/conferences/microeconomic-policies-and-economic-growth-pre-conference-2026",
        "color": C_GRAY, "bg": C_GRAY_L,
    },
]

# ── References list ──────────────────────────────────────────────
references = [
    ("[1]", "Journal of Political Economy — Current Issue",
     "https://www.journals.uchicago.edu/toc/jpe/current"),
    ("[2]", "Politics and Governance — Journal Overview (Research.com)",
     "https://research.com/journal/politics-and-governance"),
    ("[3]", "European Journal of Political Research — Cambridge Core: 'Does democracy produce quality of government?'",
     "https://www.cambridge.org/core/journals/european-journal-of-political-research/article/abs/does-democracy-produce-quality-of-government/0CA4988A1DC6C658749F9D818563E283"),
    ("[4]", "Cambridge Core — 'Public satisfaction with democracy: the role of the economy and political institutions'",
     "https://www.cambridge.org/core/journals/european-political-science-review/article/public-satisfaction-with-democracy-the-role-of-the-economy-and-political-institutions/7B09F4629DE9F5AC05736CD3851E89C6"),
    ("[5]", "Acemoglu et al. (2019) — 'Democracy Does Cause Growth', Journal of Political Economy, Vol 127(1)",
     "https://www.journals.uchicago.edu/doi/10.1086/700936"),
    ("[6]", "ICDE 2026 — International Conference on Development Economics",
     "https://icde2026.sciencesconf.org/"),
    ("[7]", "Asian Economic Development Conference 2026 (SSRN Announcement)",
     "https://www.ssrn.com/index.cfm/en/janda/announcement/?id=17715"),
    ("[8]", "UNU-WIDER Events 2026",
     "https://www.wider.unu.edu/events"),
    ("[9]", "SASE Annual Meeting 2026 — Bordeaux",
     "https://sase.org/events/2026-bordeaux/"),
    ("[10]","NBER — Microeconomic Policies and Economic Growth Pre-conference 2026",
     "https://www.nber.org/conferences/microeconomic-policies-and-economic-growth-pre-conference-2026"),
    ("[11]","INOMICS — Top Economics Conferences 2026",
     "https://inomics.com/top/conferences"),
    ("[12]","INOMICS — Economic Development, Innovation and Growth Conferences 2026",
     "https://inomics.com/top/economic-development-growth/conferences"),
    ("[13]","Princeton University Library — Political & Governance Indicators Research Guide",
     "https://libguides.princeton.edu/politics/indicators"),
    ("[14]","UC Berkeley Library — Global Development Journals Guide",
     "https://guides.lib.berkeley.edu/c.php?g=4393&p=691938"),
    ("[15]","NPS Dudley Knox Library — Key Journals in Political Economy",
     "https://libguides.nps.edu/poli-econ/journals"),
    ("[16]","Wikipedia — Democracy Indices",
     "https://en.wikipedia.org/wiki/Democracy_indices"),
    ("[17]","Di Gennaro (2024) — 'Is there a quantitative relationship between democracy and official statistics?', Statistical Journal of the IAOS",
     "https://journals.sagepub.com/doi/10.3233/SJI-240012"),
    ("[18]","Brookings — Global Economy and Development: 2025 review and 2026 outlook",
     "https://www.brookings.edu/articles/a-look-back-at-2025-and-whats-in-store-for-2026-from-the-global-economy-and-development-program/"),
]


def card_table(item, styles, is_journal=True):
    W = A4[0]
    col_w = W - 3*cm

    if is_journal:
        meta_line  = f"Impact Factor: {item['impact']}  |  {item['rank']}"
        detail_key = "focus"
        detail_label = "Focus"
    else:
        meta_line  = f"{item['date']}  |  {item['location']}"
        detail_key = "topics"
        detail_label = "Topics"

    rows = [
        [Paragraph(f"<b>{item['name']}</b>", ParagraphStyle("ct", fontSize=10,
            fontName="Helvetica-Bold", textColor=item["color"], leading=14))],
        [Paragraph(meta_line, ParagraphStyle("cl", fontSize=8,
            fontName="Helvetica", textColor=C_GRAY, leading=11))],
        [Paragraph(f"<b>{detail_label}:</b> {item[detail_key]}", ParagraphStyle("cb", fontSize=8.5,
            fontName="Helvetica", textColor=C_DARK, leading=12))],
        [Paragraph(f"<b>Relevance:</b> {item['relevance']}", ParagraphStyle("cr", fontSize=8.5,
            fontName="Helvetica", textColor=C_DARK, leading=12))],
        [Paragraph(item["url"], ParagraphStyle("cu", fontSize=7.5,
            fontName="Helvetica-Oblique", textColor=C_ACCENT, leading=10))],
    ]

    t = Table(rows, colWidths=[col_w])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), item["bg"]),
        ("BACKGROUND",    (0,0), (-1,0),  item["color"]),
        ("TEXTCOLOR",     (0,0), (-1,0),  C_WHITE),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("RIGHTPADDING",  (0,0), (-1,-1), 10),
        ("BOX",           (0,0), (-1,-1), 0.6, item["color"]),
        ("LINEBELOW",     (0,0), (-1,0),  0.5, C_WHITE),
    ]))
    return KeepTogether([t, Spacer(1, 6)])


def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=1.5*cm, rightMargin=1.5*cm,
        topMargin=1.5*cm, bottomMargin=1.5*cm,
    )
    styles = make_styles()
    story  = []

    # ── Cover ────────────────────────────────────────────────────
    cover_page(story, styles)

    # ── Section 1: Journals ──────────────────────────────────────
    story.append(Paragraph("1. Academic Journals", styles["section"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=C_DARK, spaceAfter=8))
    story.append(Paragraph(
        "The following peer-reviewed journals are the most relevant publication venues for research "
        "combining cross-country governance indices with economic development indicators.",
        styles["body"]
    ))
    story.append(Spacer(1, 6))

    for j in journals:
        story.append(card_table(j, styles, is_journal=True))

    story.append(PageBreak())

    # ── Section 2: Conferences ───────────────────────────────────
    story.append(Paragraph("2. Upcoming Conferences 2026", styles["section"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=C_DARK, spaceAfter=8))
    story.append(Paragraph(
        "Selected 2026 academic conferences with explicit tracks on governance, institutional quality, "
        "democracy indicators, and cross-country economic development analysis.",
        styles["body"]
    ))
    story.append(Spacer(1, 6))

    for c in conferences:
        story.append(card_table(c, styles, is_journal=False))

    story.append(PageBreak())

    # ── Section 3: References ─────────────────────────────────────
    story.append(Paragraph("3. Full References", styles["section"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=C_DARK, spaceAfter=8))
    story.append(Spacer(1, 4))

    W = A4[0]
    ref_data = []
    for num, title, url in references:
        ref_data.append([
            Paragraph(num, styles["ref_num"]),
            [Paragraph(title, styles["ref_body"]),
             Paragraph(url,   styles["url"])],
        ])

    ref_table = Table(ref_data, colWidths=[1.0*cm, W - 4.0*cm])
    ref_table.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
        ("RIGHTPADDING",  (0,0), (-1,-1), 4),
        ("LINEBELOW",     (0,0), (-1,-1), 0.3, colors.HexColor("#D5D8DC")),
        ("ROWBACKGROUNDS",(0,0), (-1,-1), [C_WHITE, colors.HexColor("#F8F9FA")]),
    ]))
    story.append(ref_table)

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_GRAY, spaceAfter=4))
    story.append(Paragraph(
        f"Generated: {date.today().strftime('%d %B %Y')}  |  "
        "Economic &amp; Political Indicators v2  |  Personal Research Project",
        styles["note"]
    ))

    doc.build(story)
    print(f"PDF saved: {OUTPUT}")


if __name__ == "__main__":
    build_pdf()
