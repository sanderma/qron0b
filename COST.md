# Cost ledger

What one watch costs to build.
Prices are in euro, ex VAT, checked 2026-12-04, with source. US-dollar prices (LCSC, JLC) are converted at the ECB reference rate of 2026-12-03: 1 EUR = 1.0827 USD. You pay the vendor in USD or EUR at your bank's rate on the day. "Open" means a real number needs a logged-in cart or an instant quote.

## Watch build cost

### Electronics (LCSC, live product data)

| Ref | Part | LCSC | Min. order | Cost at min. order | Used per watch |
|---|---|---|---|---|---|
| U1 | ATtiny44A-SSU (chosen MCU) | C412819 (stock 8) | 1 | €1.78 | €1.78 |
| U2 | DS1302Z (IDCHIP) | C42436898 | 5 | €0.51 | €0.10 |
| U3 | 74HC595D Nexperia | C5947 | 5 | €0.44 | €0.09 |
| D1–16 | LED 1206 red, KT-1206R | C49018 | 50 | €0.69 | €0.22 |
| R2–5 | 1K 1206 | C4410 | 100 | €0.44 | €0.02 |
| R1 | 1.5K 1206 | C26030 | 100 | €0.45 | €0.01 |
| C1–4 | 100 nF 1206 | C24497 | 20 | €0.30 | €0.06 |
| Y1 | 32.768 kHz, 3x8 mm, 6 pF (TROQ RNB32768118) | C19173168 (stock 15) | 5 | €0.52 | €0.10 |
| SW1 | C&K PTS636SK25SMTRLFS | C2689642 | 5 | €1.72 | €0.34 |
| J1 | 2x3 2.54 mm header | C65114 | 10 | €0.42 | €0.05 |
| | LCSC handling fee (order below US$15) | | | €2.77 | |
| | **LCSC subtotal** | | | **€10.06** | **€2.78** |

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
| 5 PCBs, 2-layer, 35x35 mm | JLCPCB | €1.85–3.69 (promo dependent) |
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
| SLA 9600 resin | €0.59 |
| SLA Black resin | €2.11 |
| MJF PA12 nylon | €2.09 |
| SLM 316L stainless | €10.08 |
| SLM titanium TC4 | €11.26 |

JLC3DP shipping to NL (live): Global Standard Direct Line €5.87 (0.13 kg, 10–12 days), EuroPacket €11.07, DHL €21.44.
Glass reference (Esslinger, live): round mineral 32 mm x 1 mm €1.52.

### Case (CNC aluminium) — live auto-quotes 2026-12-04

JLCCNC anonymous STEP upload (auto-price, may change after their 2–4 h manual review; default tolerance ISO 2768-m, threads and tight bores not in the price). Converted at ECB 2026-12-03: 1 EUR = 1.0827 USD = 0.834 GBP.

| Item | Source | 1 watch | 2 watches |
|---|---|---|---|
| Middle case + caseback, Al 6061, bead blast + anodize | JLCCNC | €55.81 | €94.97 |
| Pusher cap + stem, SUS304 | JLCCNC | €61.69 | €109.23 |
| JLCCNC shipping to NL (Global Standard, 10–12 days; DHL +€15) | JLCCNC | €6.34 | €6.34 |
| Glass blank, rectangular mineral 25.4 x 18.0 x 1.0, grind to 23.6 x 16.0 | Esslinger 20154-311 | €6.00 | €12.01 |
| O-rings 43x1 + 1.5x0.7 NBR70 | 123bearing.com | €1.66 | €3.33 |
| Screws M1.6x4 DIN 912 A2 (4 per watch) | Fusion Fixings UK | €0.82 | €1.25 |
| **Case total** | | **€132.32** | **€227.13** |

Not included: shipping of the glass, O-ring and screw orders (US and UK sellers), import VAT/duty on the CNC parcel.
Reference: PCBWay pre-quote for the middle case only, Al 6061 without finish: €34.89.

### Running total (known items)

| | 1 watch | 2 watches |
|---|---|---|
| LCSC parts + handling (MOQ covers 2 watches; 2nd ATtiny44A +€1.78) | €10.06 | €11.84 |
| EU duty on LCSC parcel | €18–21 | €18–21 |
| PCBs, 5 pcs, to NL (cart data point) | €15.93 | €15.93 |
| BC-2001 clip | €0.50 | €1.00 |
| Strap | €12.99 | €25.98 |
| CNC case (above) | €132.32 | €227.13 |
| **Known total** | **≈ €190–193** | **≈ €300–303 (≈ €150 per watch)** |

Still open: LCSC shipping, CR2032, shipping of glass/O-rings/screws, import charges on the CNC parcel.

Tip: EU duty is charged per category on the LCSC parcel, so it costs more than the parts. An EU seller (TME, Farnell) for the whole BOM avoids it.
