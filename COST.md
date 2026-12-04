# Cost ledger

What one watch costs to build.
Prices are ex VAT, checked 2026-12-04, with source. "Open" means a real number needs a logged-in cart or an instant quote.

## Watch build cost

### Electronics (LCSC, live product data)

| Ref | Part | LCSC | Min. order | Cost at min. order | Used per watch |
|---|---|---|---|---|---|
| U1 | ATtiny44A-SSU (chosen MCU) | C412819 (stock 8) | 1 | $1.93 | $1.93 |
| U2 | DS1302Z (IDCHIP) | C42436898 | 5 | $0.55 | $0.11 |
| U3 | 74HC595D Nexperia | C5947 | 5 | $0.48 | $0.10 |
| D1–16 | LED 1206 red, KT-1206R | C49018 | 50 | $0.75 | $0.24 |
| R2–5 | 1K 1206 | C4410 | 100 | $0.48 | $0.02 |
| R1 | 1.5K 1206 | C26030 | 100 | $0.49 | $0.01 |
| C1–4 | 100 nF 1206 | C24497 | 20 | $0.33 | $0.07 |
| Y1 | 32.768 kHz, 3x8 mm, 6 pF (TROQ RNB32768118) | C19173168 (stock 15) | 5 | $0.56 | $0.11 |
| SW1 | C&K PTS636SK25SMTRLFS | C2689642 | 5 | $1.86 | $0.37 |
| J1 | 2x3 2.54 mm header | C65114 | 10 | $0.46 | $0.05 |
| | LCSC handling fee (order < $15) | | | $3.00 | |
| | **LCSC subtotal** | | | **$10.89** | **$3.01** |

Note on LEDs: red chosen (2026-12-04). The original uses blue, but blue Vf is too close to the 3 V cell voltage.

### Other parts

| Item | Source | Price |
|---|---|---|
| BC-2001 CR2032 clip (exact footprint part) | Farnell NL 2064713 | €0.50 |
| CR2032 cell | — | Open (not priced yet) |
| 22 mm nylon strap + spring bars | Amazon.nl B0F5H8JCV8 | €12.99 |

### PCB

| Item | Source | Price |
|---|---|---|
| 5 PCBs, 2-layer, 35x35 mm | JLCPCB | $2–4 (promo dependent) |
| Real NL cart incl. shipping, tax, duty (one user, 2026-11-11) | mikrocontroller.net/topic/587014 | €15.93 total |

### Shipping and EU import charges

| Item | Price |
|---|---|
| LCSC shipping to NL | Open (needs logged-in cart) |
| EU €3 duty per product category (LCSC rule), ~6–7 categories | €18–21 |
| EU €2 handling per customs line (from 2026-11-01) | per line, collected by LCSC on most carriers |

### Reference: original printed case, live JLC3DP quotes (anonymous upload, 2026-12-04)

Per set of Bottom + TopGlass (USD, qty 1, standard build, no finishing):

| Material | Price per set |
|---|---|
| SLA 9600 resin | $0.64 |
| SLA Black resin | $2.28 |
| MJF PA12 nylon | $2.26 |
| SLM 316L stainless | $10.91 |
| SLM titanium TC4 | $12.19 |

JLC3DP shipping to NL (live): Global Standard Direct Line $6.36 (0.13 kg, 10–12 days), EuroPacket $11.99, DHL $23.21.
Glass reference (Esslinger, live): round mineral 32 mm x 1 mm $1.65.

### Case (CNC aluminium)

| Item | Price |
|---|---|
| CNC case + caseback | Pending (quote agent running) |
| Rectangular mineral glass 23.6 x 16.0 x 1.0 mm (custom cut), 4x M1.6x4 screws, O-rings 43.0x1.0 and 1.5x0.6, stainless pusher | Not priced yet |

### Running total (known items only)

| | Amount |
|---|---|
| LCSC parts + handling | $10.89 |
| BC-2001 clip | €0.50 |
| PCB order to NL (cart data point) | €15.93 |
| EU duty on LCSC parcel | €18–21 |
| Strap | €12.99 |
| **Known so far** | **≈ €58–61** (USD counted 1:1 as EUR; + LCSC shipping, CR2032, case) |

Tip: EU duty is charged per category on the LCSC parcel, so it costs more than the parts. An EU seller (TME, Farnell) for the whole BOM avoids it.
