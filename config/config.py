"""
Portfolio Monitoring Agent — Configuration
All credentials and portfolio data centralized here.
"""

# ─────────────────────────────────────────────
# CREDENTIALS (store securely — never commit to git)
# ─────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = "8954874914:AAG2Viqe-AGXTmmw6d9se9J0dWrU_sEhM5U"
TELEGRAM_CHAT_ID   = "1212152884"

FINNHUB_API_KEY    = "d85aon1r01qke7mbo0f0d85aon1r01qke7mbo0fg"

GOOGLE_SHEET_NAME  = "Alaa Portfolio Control Center"
GOOGLE_OWNER_EMAIL = "dr.alaa.uae@gmail.com"

# Webhook server settings
WEBHOOK_HOST       = "0.0.0.0"
WEBHOOK_PORT       = 8080
WEBHOOK_SECRET     = "alaa_portfolio_2026_secret"   # used to validate TradingView POSTs

# ─────────────────────────────────────────────
# TIMEZONE
# ─────────────────────────────────────────────
TIMEZONE = "Asia/Dubai"   # GMT+4

# ─────────────────────────────────────────────
# PORTFOLIO DATA
# ─────────────────────────────────────────────
PORTFOLIO = {
    "NBIS": {
        "weight": 0.12,
        "entry_low": 195,   "entry_high": 225,
        "hard_stop": 165,
        "target_low": 390,  "target_high": 440,
        "tranche_1_aed": 2880, "tranche_2_aed": 2160, "tranche_3_aed": 2160,
        "cik": "0001513845",  # Nebius Group N.V. (NBIS on Nasdaq)
        "catalyst": "Q2 2026 earnings — ARR & Meta delivery update (Aug 2026). Rule: If ARR > $2.5B and Meta on schedule → Add T2",
        "catalyst_date": "Aug 2026",
        "keywords": ["ARR", "Meta", "earnings", "guidance", "beat", "miss"],
    },
    "ALAB": {
        "weight": 0.11,
        "entry_low": 205,   "entry_high": 235,
        "hard_stop": 175,
        "target_low": 420,  "target_high": 470,
        "tranche_1_aed": 2640, "tranche_2_aed": 1980, "tranche_3_aed": 1980,
        "cik": "0001736297",  # Astera Labs, Inc.
        "catalyst": "Q2 2026 earnings — Beat $360M + raise H2 guide (Aug 2026). Rule: If beat + raise → Add T2",
        "catalyst_date": "Aug 2026",
        "keywords": ["earnings", "guidance", "beat", "miss", "revenue"],
    },
    "CCJ": {
        "weight": 0.11,
        "entry_low": 98,    "entry_high": 112,
        "hard_stop": 86,
        "target_low": 170,  "target_high": 190,
        "tranche_1_aed": 2640, "tranche_2_aed": 1980, "tranche_3_aed": 1980,
        "cik": "0001009001",  # CAMECO CORP
        "catalyst": "Saskatchewan Key Lake recovery + Q2 earnings (Jul 31, 2026). Rule: If full production restored → Add T2",
        "catalyst_date": "Jul 31, 2026",
        "keywords": ["Key Lake", "Saskatchewan", "uranium", "production", "earnings", "Westinghouse"],
    },
    "GPCR": {
        "weight": 0.08,
        "entry_low": 34,    "entry_high": 40,
        "hard_stop": 28,
        "target_low": 75,   "target_high": 85,
        "tranche_1_aed": 1920, "tranche_2_aed": 1440, "tranche_3_aed": 1440,
        "cik": "0001888886",
        "catalyst": "ADA Scientific Sessions presentation (Jun 5–9, 2026). Rule: If positive Phase 2 OLE data → Add T2",
        "catalyst_date": "Jun 5-9, 2026",
        "keywords": ["ADA", "Phase 2", "Phase 3", "FDA", "OLE", "clinical", "trial"],
    },
    "RKLB": {
        "weight": 0.08,
        "entry_low": 105,   "entry_high": 122,
        "hard_stop": 92,
        "target_low": 210,  "target_high": 240,
        "tranche_1_aed": 1920, "tranche_2_aed": 1440, "tranche_3_aed": 1440,
        "cik": "0001819994",
        "catalyst": "Neutron first launch milestone + DoD contracts (Q4 2026). Rule: If Neutron on schedule + new DoD win → Add T2",
        "catalyst_date": "Q4 2026",
        "keywords": ["Neutron", "DoD", "contract", "launch", "rocket", "NASA", "milestone"],
    },
    "HOOD": {
        "weight": 0.08,
        "entry_low": 70,    "entry_high": 82,
        "hard_stop": 58,
        "target_low": 140,  "target_high": 155,
        "tranche_1_aed": 1920, "tranche_2_aed": 1440, "tranche_3_aed": 1440,
        "cik": "0001783879",
        "catalyst": "Q2 2026 — event contracts growth (Jul 2026). Rule: If event contracts grow >250% YoY → Add T2",
        "catalyst_date": "Jul 2026",
        "keywords": ["event contracts", "earnings", "guidance", "beat", "miss", "revenue"],
    },
    "VKTX": {
        "weight": 0.07,
        "entry_low": 28,    "entry_high": 33,
        "hard_stop": 22,
        "target_low": 60,   "target_high": 72,
        "tranche_1_aed": 1680, "tranche_2_aed": 1260, "tranche_3_aed": 1260,
        "cik": "0001607678",  # Viking Therapeutics, Inc.
        "catalyst": "ADA + interim VANQUISH data (Jun 5–9, 2026). Rule: If positive interim → Add T2",
        "catalyst_date": "Jun 5-9, 2026",
        "keywords": ["ADA", "VANQUISH", "Phase 2", "Phase 3", "FDA", "clinical", "interim"],
    },
    "OKLO": {
        "weight": 0.05,
        "entry_low": 54,    "entry_high": 64,
        "hard_stop": 45,
        "target_low": 110,  "target_high": 130,
        "tranche_1_aed": 1200, "tranche_2_aed": 900, "tranche_3_aed": 900,
        "cik": "0001849056",
        "catalyst": "NRC progress + Meta Ohio site progress (Q2/Q3 2026). Rule: If NRC milestone met → Add T2",
        "catalyst_date": "Q2/Q3 2026",
        "keywords": ["NRC", "Meta", "nuclear", "license", "Ohio", "milestone", "reactor"],
    },
    "POET": {
        "weight": 0.05,
        "entry_low": 13.50, "entry_high": 17,
        "hard_stop": 11.50,
        "target_low": 32,   "target_high": 38,
        "tranche_1_aed": 1200, "tranche_2_aed": 900, "tranche_3_aed": 900,
        "cik": "0001437424",
        "catalyst": "Lumilens revenue recognition + Q2 earnings (Aug 2026). Rule: If revenue recognized → Add T2",
        "catalyst_date": "Aug 2026",
        "keywords": ["Lumilens", "revenue", "earnings", "guidance", "beat", "miss"],
    },
    "IONQ": {
        "weight": 0.04,
        "entry_low": 44,    "entry_high": 52,
        "hard_stop": 38,
        "target_low": 95,   "target_high": 105,
        "tranche_1_aed": 960, "tranche_2_aed": 720, "tranche_3_aed": 720,
        "cik": "0001824920",
        "catalyst": "Q2 revenue ≥ $65M + FY guide intact (Aug 12, 2026). Rule: If beat + guide intact → Add T2",
        "catalyst_date": "Aug 12, 2026",
        "keywords": ["quantum", "revenue", "earnings", "guidance", "beat", "miss", "contract"],
    },
}

# ─────────────────────────────────────────────
# CAPITAL SETTINGS
# ─────────────────────────────────────────────
INITIAL_CAPITAL_AED = 60000
MONTHLY_ADDITION_AED = 4000
USD_TO_AED = 3.67   # approximate fixed rate

# ─────────────────────────────────────────────
# NEWS FILTER — trusted sources
# ─────────────────────────────────────────────
TRUSTED_SOURCES = [
    "reuters", "bloomberg", "cnbc", "seekingalpha", "marketwatch",
    "sec.gov", "businesswire", "prnewswire", "globenewswire",
    "thestreet", "barrons", "wsj", "ft.com", "yahoo finance"
]

NEWS_KEYWORDS = [
    "earnings", "guidance", "beat", "miss", "contract", "partnership",
    "FDA", "Phase 3", "NRC", "8-K", "acquisition",
    "upgrade", "downgrade", "Meta", "Lumilens",
    "Westinghouse", "Neutron", "event contracts",
    "ARR", "Key Lake", "VANQUISH", "ADA", "DoD",
    "revenue", "quarterly", "annual", "results"
]

# ─────────────────────────────────────────────
# SCHEDULE SETTINGS (Dubai time)
# ─────────────────────────────────────────────
NEWS_CHECK_TIMES_DUBAI = ["17:00", "00:30"]   # twice daily
EARNINGS_CHECK_TIME_DUBAI = "08:00"            # daily
SEC_CHECK_INTERVAL_MINUTES = 60               # every hour during US hours
SEC_ACTIVE_HOURS_DUBAI = (14, 4)              # 14:30–04:00 Dubai = US market + extended
