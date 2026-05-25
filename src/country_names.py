"""Resolve country codes (ISO3 + Polity5 + IMF aggregates) to readable names."""

import pycountry


# Polity5 / Freedom House short codes that don't match ISO3,
# plus IMF WEO regional aggregate codes (suffix Q).
OVERRIDES = {
    # Polity5 / FH legacy codes
    "ALG": "Algeria", "ANG": "Angola", "AUL": "Australia", "BAH": "Bahrain",
    "BFO": "Burkina Faso", "BHU": "Bhutan", "BNG": "Bangladesh",
    "BOS": "Bosnia & Herzegovina", "BUI": "Burundi", "BUL": "Bulgaria",
    "CAO": "Cambodia", "CDI": "Côte d'Ivoire", "CEN": "Central African Republic",
    "CHA": "Chad", "CON": "Republic of Congo", "COS": "Costa Rica",
    "CRO": "Croatia", "CZR": "Czech Republic", "DRC": "DR Congo",
    "DRV": "Vietnam", "EQG": "Equatorial Guinea", "ETH": "Ethiopia",
    "ETM": "East Timor", "GMY": "Germany", "GNB": "Guinea-Bissau",
    "GRG": "Georgia", "GUI": "Guinea", "HAI": "Haiti", "HON": "Honduras",
    "INS": "Indonesia", "IRN": "Iran", "IVO": "Côte d'Ivoire",
    "KOS": "Kosovo", "KZK": "Kazakhstan", "KYR": "Kyrgyzstan",
    "LAO": "Laos", "LAT": "Latvia", "LEB": "Lebanon", "LES": "Lesotho",
    "LIT": "Lithuania", "MAA": "Mauritania", "MAC": "North Macedonia",
    "MAG": "Madagascar", "MAS": "Malaysia", "MAW": "Malawi", "MLI": "Mali",
    "MNG": "Mongolia", "MON": "Montenegro", "MOR": "Morocco", "MYA": "Myanmar",
    "MZM": "Mozambique", "NEP": "Nepal", "NEW": "New Zealand",
    "NIC": "Nicaragua", "NIG": "Nigeria", "NIR": "Niger", "OMA": "Oman",
    "PAR": "Paraguay", "PHI": "Philippines", "POL": "Poland", "POR": "Portugal",
    "PRK": "North Korea", "ROK": "South Korea", "RUM": "Romania",
    "RUS": "Russia", "RVN": "Vietnam (Republic)", "SAF": "South Africa",
    "SAL": "El Salvador", "SAU": "Saudi Arabia", "SIE": "Sierra Leone",
    "SIN": "Singapore", "SLO": "Slovenia", "SLV": "Slovakia",
    "SOL": "Solomon Islands", "SPN": "Spain", "SRI": "Sri Lanka",
    "SSD": "South Sudan", "SUD": "Sudan", "SWA": "Eswatini", "SWD": "Sweden",
    "SWZ": "Switzerland", "SYR": "Syria", "TAJ": "Tajikistan", "TAW": "Taiwan",
    "TAZ": "Tanzania", "THI": "Thailand", "TKM": "Turkmenistan", "TOG": "Togo",
    "TRI": "Trinidad & Tobago", "UAE": "United Arab Emirates",
    "UKG": "United Kingdom", "USA": "United States", "UZB": "Uzbekistan",
    "VEN": "Venezuela", "YEM": "Yemen", "YUG": "Yugoslavia", "ZAM": "Zambia",
    "ZIM": "Zimbabwe", "BOT": "Botswana", "CAM": "Cameroon", "CAP": "Cape Verde",
    "DEN": "Denmark", "ETI": "Ethiopia", "FRN": "France", "GAM": "Gambia",
    "GUA": "Guatemala", "IRE": "Ireland", "KUW": "Kuwait", "LIB": "Liberia",
    "MAE": "Mauritius", "MAL": "Malaysia", "MLD": "Moldova", "MNT": "Mauritania",
    "NTH": "Netherlands", "SER": "Serbia", "URU": "Uruguay", "UVK": "Kosovo",
    "VIE": "Vietnam", "WBG": "Palestine (West Bank & Gaza)", "XKX": "Kosovo",
    "YGS": "Yugoslavia (Serbia & Montenegro)", "ZAI": "Zaire (DRC)",

    # IMF regional aggregates
    "AFQ": "Sub-Saharan Africa (IMF agg.)", "APQ": "Asia & Pacific (IMF agg.)",
    "AZQ": "Caucasus & Central Asia (IMF agg.)", "CAQ": "Central Asia (IMF agg.)",
    "CBQ": "Caribbean (IMF agg.)", "CMQ": "Central America (IMF agg.)",
    "EAQ": "Emerging Asia (IMF agg.)",
    "EDE": "Emerging & Developing Economies (IMF agg.)",
    "EEQ": "Emerging Europe (IMF agg.)", "EUQ": "Europe (IMF agg.)",
    "MEQ": "Middle East (IMF agg.)", "NAQ": "North America (IMF agg.)",
    "NMQ": "Middle East & N. Africa (IMF agg.)",
    "PIQ": "Pacific Islands (IMF agg.)", "SAQ": "South America (IMF agg.)",
    "SEQ": "ASEAN-5 (IMF agg.)", "SMQ": "South Asia (IMF agg.)",
    "SSQ": "Sub-Saharan Africa (IMF agg.)", "WEQ": "Western Europe (IMF agg.)",
    "WHQ": "Western Hemisphere (IMF agg.)",
    "OAE": "Other Advanced Economies (IMF agg.)",
    "SSA": "Sub-Saharan Africa (agg.)", "SSU": "Former USSR",
    "OAQ": "Other Areas (IMF agg.)",
}


def code_to_name(code: str) -> str:
    """Resolve a 3-letter country code to a readable name."""
    if not isinstance(code, str):
        return str(code)
    try:
        c = pycountry.countries.get(alpha_3=code)
        if c:
            return c.common_name if hasattr(c, "common_name") else c.name
    except (KeyError, AttributeError):
        pass
    return OVERRIDES.get(code, code)
