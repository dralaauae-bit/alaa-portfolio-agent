# TradingView Alert Configurations — Alaa Portfolio Agent
## 30 Alerts (10 Stocks × 3 Alert Types)

**Webhook URL (paste into every alert):**
```
https://8080-ihprfdo7ptehlex132ohg-6ffe7285.sg1.manus.computer/webhook/tradingview
```

> **Security Note:** This URL is your private webhook. Do not share it publicly.
> All credentials and logic live on the server — TradingView only sends price data.

---

## How to Create Each Alert in TradingView

1. Open the chart for the ticker
2. Click **Alert** (clock icon) → **Create Alert**
3. Set the **Condition** as described below
4. Set **Trigger**: `Once Per Bar Close`
5. Set **Expiration**: `Open-ended alert`
6. Under **Notifications**: Enable **Webhook URL** and paste the URL above
7. Under **Message**: Paste the exact JSON below (replace nothing — TradingView fills `{{close}}` automatically)
8. Click **Create**

---

## STOCK 1: NBIS (Neurobasis)
**Entry Range:** $195–$225 | **Hard Stop:** $165 | **Target:** $390–$440

### Alert 1A — NBIS ENTRY
- **Condition:** `NBIS` → `Crossing Up` → `195` AND `NBIS` → `Less Than` → `225`
- **Simpler approach:** Use `NBIS` → `Entering Channel` → Lower: `195`, Upper: `225`
- **Trigger:** Once Per Bar Close
- **Message (JSON):**
```json
{"ticker":"NBIS","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $195-$225"}
```

### Alert 1B — NBIS STOP
- **Condition:** `NBIS` → `Crossing Down` → `165`
- **Trigger:** Once Per Bar Close
- **Message (JSON):**
```json
{"ticker":"NBIS","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $165 breached"}
```

### Alert 1C — NBIS TARGET
- **Condition:** `NBIS` → `Crossing Up` → `390`
- **Trigger:** Once Per Bar Close
- **Message (JSON):**
```json
{"ticker":"NBIS","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $390-$440 reached"}
```

---

## STOCK 2: ALAB (Astera Labs)
**Entry Range:** $205–$235 | **Hard Stop:** $175 | **Target:** $420–$470

### Alert 2A — ALAB ENTRY
- **Condition:** `ALAB` → `Entering Channel` → Lower: `205`, Upper: `235`
- **Message (JSON):**
```json
{"ticker":"ALAB","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $205-$235"}
```

### Alert 2B — ALAB STOP
- **Condition:** `ALAB` → `Crossing Down` → `175`
- **Message (JSON):**
```json
{"ticker":"ALAB","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $175 breached"}
```

### Alert 2C — ALAB TARGET
- **Condition:** `ALAB` → `Crossing Up` → `420`
- **Message (JSON):**
```json
{"ticker":"ALAB","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $420-$470 reached"}
```

---

## STOCK 3: CCJ (Cameco)
**Entry Range:** $98–$112 | **Hard Stop:** $86 | **Target:** $170–$190

### Alert 3A — CCJ ENTRY
- **Condition:** `CCJ` → `Entering Channel` → Lower: `98`, Upper: `112`
- **Message (JSON):**
```json
{"ticker":"CCJ","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $98-$112"}
```

### Alert 3B — CCJ STOP
- **Condition:** `CCJ` → `Crossing Down` → `86`
- **Message (JSON):**
```json
{"ticker":"CCJ","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $86 breached"}
```

### Alert 3C — CCJ TARGET
- **Condition:** `CCJ` → `Crossing Up` → `170`
- **Message (JSON):**
```json
{"ticker":"CCJ","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $170-$190 reached"}
```

---

## STOCK 4: GPCR (Structure Therapeutics)
**Entry Range:** $34–$40 | **Hard Stop:** $28 | **Target:** $75–$85

### Alert 4A — GPCR ENTRY
- **Condition:** `GPCR` → `Entering Channel` → Lower: `34`, Upper: `40`
- **Message (JSON):**
```json
{"ticker":"GPCR","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $34-$40"}
```

### Alert 4B — GPCR STOP
- **Condition:** `GPCR` → `Crossing Down` → `28`
- **Message (JSON):**
```json
{"ticker":"GPCR","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $28 breached"}
```

### Alert 4C — GPCR TARGET
- **Condition:** `GPCR` → `Crossing Up` → `75`
- **Message (JSON):**
```json
{"ticker":"GPCR","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $75-$85 reached"}
```

---

## STOCK 5: RKLB (Rocket Lab)
**Entry Range:** $105–$122 | **Hard Stop:** $92 | **Target:** $210–$240

### Alert 5A — RKLB ENTRY
- **Condition:** `RKLB` → `Entering Channel` → Lower: `105`, Upper: `122`
- **Message (JSON):**
```json
{"ticker":"RKLB","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $105-$122"}
```

### Alert 5B — RKLB STOP
- **Condition:** `RKLB` → `Crossing Down` → `92`
- **Message (JSON):**
```json
{"ticker":"RKLB","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $92 breached"}
```

### Alert 5C — RKLB TARGET
- **Condition:** `RKLB` → `Crossing Up` → `210`
- **Message (JSON):**
```json
{"ticker":"RKLB","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $210-$240 reached"}
```

---

## STOCK 6: HOOD (Robinhood Markets)
**Entry Range:** $70–$82 | **Hard Stop:** $58 | **Target:** $140–$155

### Alert 6A — HOOD ENTRY
- **Condition:** `HOOD` → `Entering Channel` → Lower: `70`, Upper: `82`
- **Message (JSON):**
```json
{"ticker":"HOOD","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $70-$82"}
```

### Alert 6B — HOOD STOP
- **Condition:** `HOOD` → `Crossing Down` → `58`
- **Message (JSON):**
```json
{"ticker":"HOOD","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $58 breached"}
```

### Alert 6C — HOOD TARGET
- **Condition:** `HOOD` → `Crossing Up` → `140`
- **Message (JSON):**
```json
{"ticker":"HOOD","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $140-$155 reached"}
```

---

## STOCK 7: VKTX (Viking Therapeutics)
**Entry Range:** $28–$33 | **Hard Stop:** $22 | **Target:** $60–$72

### Alert 7A — VKTX ENTRY
- **Condition:** `VKTX` → `Entering Channel` → Lower: `28`, Upper: `33`
- **Message (JSON):**
```json
{"ticker":"VKTX","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $28-$33"}
```

### Alert 7B — VKTX STOP
- **Condition:** `VKTX` → `Crossing Down` → `22`
- **Message (JSON):**
```json
{"ticker":"VKTX","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $22 breached"}
```

### Alert 7C — VKTX TARGET
- **Condition:** `VKTX` → `Crossing Up` → `60`
- **Message (JSON):**
```json
{"ticker":"VKTX","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $60-$72 reached"}
```

---

## STOCK 8: OKLO (Oklo Inc.)
**Entry Range:** $54–$64 | **Hard Stop:** $45 | **Target:** $110–$130

### Alert 8A — OKLO ENTRY
- **Condition:** `OKLO` → `Entering Channel` → Lower: `54`, Upper: `64`
- **Message (JSON):**
```json
{"ticker":"OKLO","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $54-$64"}
```

### Alert 8B — OKLO STOP
- **Condition:** `OKLO` → `Crossing Down` → `45`
- **Message (JSON):**
```json
{"ticker":"OKLO","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $45 breached"}
```

### Alert 8C — OKLO TARGET
- **Condition:** `OKLO` → `Crossing Up` → `110`
- **Message (JSON):**
```json
{"ticker":"OKLO","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $110-$130 reached"}
```

---

## STOCK 9: POET (POET Technologies)
**Entry Range:** $13.50–$17 | **Hard Stop:** $11.50 | **Target:** $32–$38

### Alert 9A — POET ENTRY
- **Condition:** `POET` → `Entering Channel` → Lower: `13.5`, Upper: `17`
- **Message (JSON):**
```json
{"ticker":"POET","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $13.50-$17"}
```

### Alert 9B — POET STOP
- **Condition:** `POET` → `Crossing Down` → `11.5`
- **Message (JSON):**
```json
{"ticker":"POET","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $11.50 breached"}
```

### Alert 9C — POET TARGET
- **Condition:** `POET` → `Crossing Up` → `32`
- **Message (JSON):**
```json
{"ticker":"POET","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $32-$38 reached"}
```

---

## STOCK 10: IONQ (IonQ Inc.)
**Entry Range:** $44–$52 | **Hard Stop:** $38 | **Target:** $95–$105

### Alert 10A — IONQ ENTRY
- **Condition:** `IONQ` → `Entering Channel` → Lower: `44`, Upper: `52`
- **Message (JSON):**
```json
{"ticker":"IONQ","price":"{{close}}","alert_type":"ENTRY","rule":"Price entered approved entry zone $44-$52"}
```

### Alert 10B — IONQ STOP
- **Condition:** `IONQ` → `Crossing Down` → `38`
- **Message (JSON):**
```json
{"ticker":"IONQ","price":"{{close}}","alert_type":"STOP","rule":"Hard stop $38 breached"}
```

### Alert 10C — IONQ TARGET
- **Condition:** `IONQ` → `Crossing Up` → `95`
- **Message (JSON):**
```json
{"ticker":"IONQ","price":"{{close}}","alert_type":"TARGET","rule":"Target zone $95-$105 reached"}
```

---

## Quick Reference Table

| # | Ticker | Entry Low | Entry High | Hard Stop | Target Low | Target High |
|---|--------|-----------|------------|-----------|------------|-------------|
| 1 | NBIS   | 195       | 225        | 165       | 390        | 440         |
| 2 | ALAB   | 205       | 235        | 175       | 420        | 470         |
| 3 | CCJ    | 98        | 112        | 86        | 170        | 190         |
| 4 | GPCR   | 34        | 40         | 28        | 75         | 85          |
| 5 | RKLB   | 105       | 122        | 92        | 210        | 240         |
| 6 | HOOD   | 70        | 82         | 58        | 140        | 155         |
| 7 | VKTX   | 28        | 33         | 22        | 60         | 72          |
| 8 | OKLO   | 54        | 64         | 45        | 110        | 130         |
| 9 | POET   | 13.50     | 17         | 11.50     | 32         | 38          |
| 10| IONQ   | 44        | 52         | 38        | 95         | 105         |

---

## Important Notes

1. **Webhook URL is session-specific** — if the server restarts, the URL may change. The permanent solution is to deploy on a VPS (see manual).
2. **TradingView `{{close}}`** is a built-in variable that TradingView replaces with the actual closing price — do not change it.
3. **Never include** your Bot Token or API keys in TradingView messages.
4. **Test each alert** after creation by manually triggering it from TradingView's alert dialog.
5. For **POET** (trades on Nasdaq as POET): use the exact symbol `POET` in TradingView.
