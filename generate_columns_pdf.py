from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER

OUTPUT = "data/Column_Reference.pdf"

columns = [
    # Key
    ("country_code", "Key", "3-letter ISO3 country/territory code (primary key)"),
    ("year", "Key", "Year of observation (primary key)"),
    # WGI
    ("wgi_voice_accountability", "WGI", "Extent citizens can participate in government; freedom of expression & media"),
    ("wgi_political_stability", "WGI", "Likelihood of political instability, violence, or terrorism"),
    ("wgi_govt_effectiveness", "WGI", "Quality of public services, civil service, and policy implementation"),
    ("wgi_regulatory_quality", "WGI", "Ability to formulate sound policies promoting private sector development"),
    ("wgi_rule_of_law", "WGI", "Confidence in and adherence to rules, contract enforcement, property rights"),
    ("wgi_control_of_corruption", "WGI", "Extent to which public power is used for private gain"),
    # IMF
    ("imf_gdp_growth_pct", "IMF WEO", "Annual real GDP growth rate (%)"),
    ("imf_inflation_pct", "IMF WEO", "Annual consumer price inflation rate (%)"),
    ("imf_unemployment_pct", "IMF WEO", "Unemployment rate as % of total labor force"),
    ("imf_current_account_usd_bn", "IMF WEO", "Current account balance (USD billions)"),
    ("imf_govt_debt_pct_gdp", "IMF WEO", "General government gross debt as % of GDP"),
    ("imf_gdp_usd_bn", "IMF WEO", "Nominal GDP in USD billions"),
    # V-Dem
    ("vdem_electoral_democracy", "V-Dem", "Index of free & fair elections, suffrage, and clean vote (0-1)"),
    ("vdem_liberal_democracy", "V-Dem", "Electoral democracy plus protection of individual liberties (0-1)"),
    ("vdem_participatory_democracy", "V-Dem", "Civil society participation and direct democracy mechanisms (0-1)"),
    # Freedom House
    ("fh_status", "Freedom House", "Aggregate status: Free / Partly Free / Not Free"),
    ("fh_political_rights_rating", "Freedom House", "Political rights rating (1=most free, 7=least free)"),
    ("fh_civil_liberties_rating", "Freedom House", "Civil liberties rating (1=most free, 7=least free)"),
    ("fh_political_rights_score", "Freedom House", "Raw political rights score (0-40)"),
    ("fh_civil_liberties_score", "Freedom House", "Raw civil liberties score (0-60)"),
    ("fh_total_score", "Freedom House", "Combined freedom score (0-100)"),
    # Polity5
    ("polity_democ", "Polity5", "Democracy institutionalization score (0-10)"),
    ("polity_autoc", "Polity5", "Autocracy institutionalization score (0-10)"),
    ("polity_score", "Polity5", "Combined polity score: democ minus autoc (-10 to +10)"),
    ("polity2_score", "Polity5", "Revised polity score; handles interregnum/transition periods (-10 to +10)"),
    ("polity_durable", "Polity5", "Years since last major regime change (regime durability)"),
    ("polity_exec_constraints", "Polity5", "Constraints on chief executive (1-7 scale)"),
    ("polity_party_competition", "Polity5", "Competitiveness of political participation (1-5 scale)"),
    # HDI
    ("hdi_value", "UNDP HDI", "Human Development Index composite score (0-1) — DROPPED in cleaning"),
    ("hdi_life_expectancy", "UNDP HDI", "Life expectancy at birth (years) — DROPPED in cleaning"),
    ("hdi_mean_schooling_yrs", "UNDP HDI", "Average years of schooling for adults 25+ — DROPPED in cleaning"),
    ("hdi_expected_schooling_yrs", "UNDP HDI", "Expected years of schooling for children — DROPPED in cleaning"),
    ("hdi_gni_per_capita_ppp", "UNDP HDI", "Gross national income per capita, PPP (USD) — DROPPED in cleaning"),
]

source_colors = {
    "Key":          colors.HexColor("#2C3E50"),
    "WGI":          colors.HexColor("#1A5276"),
    "IMF WEO":      colors.HexColor("#145A32"),
    "V-Dem":        colors.HexColor("#6E2F8A"),
    "Freedom House":colors.HexColor("#B7770D"),
    "Polity5":      colors.HexColor("#922B21"),
    "UNDP HDI":     colors.HexColor("#717D7E"),
}

source_bg = {
    "Key":          colors.HexColor("#D5D8DC"),
    "WGI":          colors.HexColor("#D6EAF8"),
    "IMF WEO":      colors.HexColor("#D5F5E3"),
    "V-Dem":        colors.HexColor("#E8DAEF"),
    "Freedom House":colors.HexColor("#FDEBD0"),
    "Polity5":      colors.HexColor("#FADBD8"),
    "UNDP HDI":     colors.HexColor("#EAECEE"),
}

def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=A4,
        leftMargin=1.5*cm, rightMargin=1.5*cm,
        topMargin=1.8*cm, bottomMargin=1.8*cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", fontSize=16, leading=20,
                                  alignment=TA_CENTER, fontName="Helvetica-Bold",
                                  textColor=colors.HexColor("#1B2631"), spaceAfter=4)
    sub_style   = ParagraphStyle("sub", fontSize=9, leading=12,
                                  alignment=TA_CENTER, fontName="Helvetica",
                                  textColor=colors.HexColor("#5D6D7E"), spaceAfter=14)
    note_style  = ParagraphStyle("note", fontSize=8, leading=11,
                                  fontName="Helvetica-Oblique",
                                  textColor=colors.HexColor("#717D7E"))

    story = []
    story.append(Paragraph("Economic &amp; Political Indicators", title_style))
    story.append(Paragraph("Merged Dataset — Column Reference (35 columns × 8,703 rows)", sub_style))

    # Table header
    header = ["#", "Column Name", "Source", "Description"]
    data   = [header]

    for i, (col, src, desc) in enumerate(columns, start=1):
        data.append([str(i), col, src, desc])

    col_widths = [1*cm, 5.5*cm, 3*cm, 8.2*cm]

    table = Table(data, colWidths=col_widths, repeatRows=1)

    # Base style
    ts = TableStyle([
        # Header row
        ("BACKGROUND",   (0, 0), (-1, 0), colors.HexColor("#1B2631")),
        ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 8.5),
        ("ALIGN",        (0, 0), (-1, 0), "CENTER"),
        ("BOTTOMPADDING",(0, 0), (-1, 0), 6),
        ("TOPPADDING",   (0, 0), (-1, 0), 6),
        # Body
        ("FONTNAME",     (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",     (0, 1), (-1, -1), 7.5),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN",        (0, 1), (0, -1),  "CENTER"),
        ("ALIGN",        (2, 1), (2, -1),  "CENTER"),
        ("TOPPADDING",   (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 1), (-1, -1), 4),
        ("GRID",         (0, 0), (-1, -1), 0.4, colors.HexColor("#BDC3C7")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F9FA")]),
    ])

    # Per-source row colouring
    for i, (col, src, _) in enumerate(columns, start=1):
        bg  = source_bg.get(src, colors.white)
        fg  = source_colors.get(src, colors.black)
        # Tint the source cell
        ts.add("BACKGROUND", (2, i), (2, i), bg)
        ts.add("TEXTCOLOR",  (2, i), (2, i), fg)
        ts.add("FONTNAME",   (2, i), (2, i), "Helvetica-Bold")
        # Tint HDI rows (dropped)
        if src == "UNDP HDI":
            ts.add("TEXTCOLOR", (1, i), (1, i), colors.HexColor("#909497"))
            ts.add("TEXTCOLOR", (3, i), (3, i), colors.HexColor("#909497"))

    table.setStyle(ts)
    story.append(table)

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "* UNDP HDI columns (rows 31-35) are dropped during cleaning due to 97.9% missing data (only 2022 available).  "
        "The cleaned dataset retains 30 columns.",
        note_style
    ))

    doc.build(story)
    print(f"PDF saved: {OUTPUT}")

if __name__ == "__main__":
    build_pdf()
