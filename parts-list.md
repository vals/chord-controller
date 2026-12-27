# Chord controller: order list v0.8

For board **rev 0.3**. Goal: everything in hand by about 2026-12-20. Prices and stock were read from the linked pages on 2026-12-06 (US Pacific) unless a row says otherwise. Arrival dates are my estimates from each shop's stated dispatch and transit times, assuming you order on 2026-12-06 or 07 and pick the shipping method named; they are not promises from the shops.

**New in v0.6:** JLCPCB can solder the 11 smallest parts onto the board for you (section 6). The list below assumes you take that option, so those parts are no longer in the DigiKey order. If you would rather solder everything yourself, the removed rows are listed at the end of section 1.

All six orders can be placed now, including the PCB. What changed to make that possible is in section 7, with the risks that remain.

| # | Order | Shipping to pick | Expected arrival |
| --- | --- | --- | --- |
| 1 | DigiKey: optocoupler, jacks, power switch, battery socket, LED | Any 2 to 3 day option | Dec 9 to 11 |
| 2 | splitkb: switches, sockets, keycaps | FedEx Priority | Dec 10 to 16 |
| 3 | Adafruit: encoder, knob, battery | UPS, not USPS | Dec 10 to 15 |
| 4 | RobotShop: XIAO | Fastest offered | Dec 10 to 16 |
| 5 | Display: generic module, Amazon or similar | Standard | Dec 8 to 12 |
| 6 | Black PCB with small parts fitted: JLCPCB | DHL or FedEx Express | Dec 13 to 20 |

## 1. DigiKey

| Part | Part number | Qty | Price each | Notes |
| --- | --- | --- | --- | --- |
| Optocoupler, DIP-6 (U2) | [H11L1M](https://www.digikey.com/en/products/detail/onsemi/H11L1M/284866) | 2 | $1.69 | 48,150 in stock. 1 needed |
| 3.5 mm TRS jack (J1, J2) | SJ1-3523N (Same Sky, formerly CUI) | 3 | about $1.20 | **New in rev 0.3.** 230,269 in stock, read on DigiKey Finland at EUR 1.07. 2 needed |
| Slide switch, right angle, 4 mm lever (SW16) | [OS102011MA1QN1](https://www.digikey.com/short/41mc094h) (C&K) | 2 | about $0.70 | **New in rev 0.3**, fingertip-friendly. 125,102 in stock, read on DigiKey UK at GBP 0.53. 1 needed |
| Battery socket, JST-PH 2-pin right angle (J3) | [S2B-PH-K-S](https://www.digikey.com/short/41b2w40z) | 2 | about $0.15 | Price read on the UK site in October |
| LED 0805, green (LED1) | LTST-C170KGKT | 5 | about $0.30 | Not price-checked. Any 0805 LED colour works. It sits on the front of the board, so JLCPCB's one-sided assembly does not fit it |

About $12 before shipping.

**Only if you skip JLCPCB assembly**, add: MCP23017-E/SO x2 ($1.62, U3), 1N4148W-7-F x5 (D1), 0805 resistors x10 each of RC0805FR-0710RL, -0733RL, -07220RL, -071KL, -074K7L (R1 to R7), and CL21B104KBCNNNC x10 (C1, C2). That adds about $10.

## 2. Keyboard parts (switches, sockets, keycaps)

Recommended: **splitkb with FedEx Priority**. It is one parcel, it has the quiet switches, and it fits the deadline: most orders leave in 2 to 3 work days (they dispatch Mon, Tue and Thu) and FedEx Priority is 1 to 3 working days to the US. Their policy says customs charges may apply and are paid separately. Shipping price is shown in the cart; I could not read it.

| Part | Qty to order | Price | Notes |
| --- | --- | --- | --- |
| [Ambients silent Choc switches](https://splitkb.com/products/ambients-kailh-low-profile-choc-switches), variant **Twilight (linear / 35gf) / 10 switches** | 2 packs (20) | EUR 8.47 per 10 | 15 needed. Firmer option: Bokeh (50gf) |
| [Kailh hotswap sockets](https://splitkb.com/products/kailh-hotswap-sockets), variant **Choc / Black** | 1 pack (50) | EUR 6.57 | 15 needed. The variant must say Choc |
| [Blank MBK Choc keycaps](https://splitkb.com/products/blank-mbk-choc-low-profile-keycaps), 10 x 1u, **black** | 2 packs (20) | EUR 3.68 per 10 | 15 needed. Backup only: Valentine is printing keycaps |

About EUR 31 before shipping. The pages did not show stock counts.

**North America alternative** (three small parcels, timing less certain because two of the shops do not state it):

| Part | Shop | Qty | Price |
| --- | --- | --- | --- |
| [Kailh Choc V1 Red](https://keeb.io/products/kailh-choc-low-profile-switches-v1) starter switches (linear, 50 gf, not silent) | keeb.io, North Carolina; typically ships in 3 to 4 business days | 18 | $0.60 each |
| [Flat blank Choc keycaps](https://keeb.io/products/kailh-choc-blank-keycaps), 1u | keeb.io | 20 | $0.15 each |
| [Hot-swap sockets](https://keebmaker.com/products/key-switch-hotswap-sockets), style **Kailh Choc** | keebmaker; most orders ship in 2 to 3 business days | 20 | $0.27 each |
| [Ambients Twilight quiet switches](https://lowprokb.ca/products/ambients-silent-choc-switches), optional | lowprokb.ca, Canada; shipping time not stated | 2 packs | $9.00 per 10 |

## 3. Adafruit

| Part | Qty | Price | Notes |
| --- | --- | --- | --- |
| [Rotary encoder + knob, product 377](https://www.adafruit.com/products/377) (ENC1) | 1 | $4.50 | In stock. The page warns that USPS orders are delayed, so choose UPS |
| [Anodized aluminum knob, black, 20 mm, product 5527](https://www.adafruit.com/product/5527) | 1 | $2.95 | **New in v0.8.** 58 in stock. Replaces the knob that comes with the encoder, which is too narrow to cover the opening in the case. 20 mm wide, 12.5 mm tall, 6 mm hole with a set screw (needs a 2 mm hex key, not included). The encoder is a Bourns PEC11-4215F, which by its part code has a 6 mm flatted shaft; I did not open the datasheet to confirm |
| Lithium polymer battery 3.7 V 1200 mAh, product 258 | 1 | $9.95 | Not re-read today. [Mouser listed it](https://www.mouser.com/ProductDetail/485-258) at $9.95 with 212 in stock on 2026-12-05. Alternative: [PiShop 503759](https://www.pishop.us/product/lithium-ion-polymer-battery-3-7v-1200mah-503759/), $9.95, 5 x 37 x 59 mm |

Check the battery's wire polarity against the board before plugging it in. Sellers do not all wire JST-PH cells the same way.

## 4. RobotShop

| Part | Qty | Price | Notes |
| --- | --- | --- | --- |
| [Seeed Studio XIAO nRF52840 Plus](https://www.robotshop.com/products/seeed-studio-xiao-nrf52840-plus) (U1), Seeed part 102010672 | 2 (one spare) | $11.19 | 8 in stock. Must be the **Plus**, not the Sense Plus and not the original XIAO nRF52840. I could not read RobotShop's delivery time; if checkout shows more than a week, look for the same Seeed part number at Mouser or Amazon |

## 5. Display

Buy a **generic 0.91" OLED module: 128 x 32, SSD1306, I2C, with a 4-pin header on one short end**, labelled GND, VCC, SCL (or SCK), SDA. These are sold in multi-packs on Amazon and similar for roughly $2 to 4 each (price from memory, no specific listing checked). Fast domestic shipping is the reason for this choice over the Waveshare module in the earlier list, whose connector type I could not confirm.

The board has two display headers side by side, J4 and J5, carrying the same four signals in opposite directions, and each pin is labelled on the board. Fit the display on whichever header matches the labels printed on the module. A module whose VCC and GND are swapped relative to that order (VCC first, then GND) fits neither, so check the listing photo.

## 6. PCB

Upload `kicad/gerbers/chord-controller-rev0.3-gerbers.zip` to [JLCPCB](https://jlcpcb.com).

| Setting | Value |
| --- | --- |
| Layers | 2 |
| Size | 136 x 70 mm (read from the file) |
| Quantity | 5 (the minimum) |
| Thickness | 1.6 mm |
| Material, copper | FR-4, 1 oz |
| Surface finish | HASL lead-free |
| Colour | **Black** (your choice, 2026-12-06). JLCPCB's Economic assembly accepts black at 1.6 mm with HASL finish only, which is what this table has. Their blog says colours cost the same on most 2-layer orders, and rates green as the fastest build and black as "standard" without giving days. Compare the build time shown for black and green on the order page before paying |
| PCB assembly | On, see below. Everything else default, no separate stencil |
| Shipping | DHL Express or FedEx, not the economy options |

Cost: the $2 special only covers boards up to about 100 x 100 mm, so this one is priced normally. I could not read a live quote; expect roughly $10 to 30 for five boards, plus $20 to 30 express shipping, plus the US import tariff JLCPCB adds at checkout. They list a surcharge for "keyboard-style designs" that may or may not be applied to this board. Build time is normally 2 to 4 days; the order page shows it before you pay.

### Assembly: let JLCPCB fit the small parts

Turn on **PCB Assembly** on the order page and choose **Economic**, **Bottom side**, and tick **Confirm parts placement** ($0.45) so their engineer checks orientation. Their capabilities page gives 2 as the smallest assembled quantity, so assemble 2 of the 5 if the order page offers it. Then upload the two files in `kicad/jlcpcb/`: `bom.csv` and `cpl.csv`.

| JLCPCB fits (all on the back) | Their part number | Their class |
| --- | --- | --- |
| U3 I/O expander MCP23017-E/SO | C47023 | Extended |
| R1 33 ohm | C17634 | Basic |
| R2 10 ohm | C17415 | Basic |
| R3 220 ohm | C17557 | Basic |
| R4, R5 1 k | C17513 | Basic |
| R6, R7 4.7 k | C17673 | Basic |
| C1, C2 100 nF | C49678 | Basic |
| D1 1N4148W | C81598 | Basic |

**You still solder by hand:** the 15 hot-swap sockets (30 large pads), the XIAO, the optocoupler U2, the two jacks, the power switch, the battery socket, the encoder, the display header, and the beat LED (the only small part left, on the front).

**Added cost**, from JLCPCB's price article dated 2026-10-22: $8.18 setup, $1.53 stencil, $3.07 for the one Extended part, under $0.10 per board for soldering, plus the parts themselves. I could not read their part prices or stock; DigiKey charges $1.62 for the expander and the rest cost cents. Expect roughly **$15 to 25 extra**, against about $10 of parts removed from the DigiKey order.

**Added time:** their FAQ says assembly starts when the bare boards are done and 90% of orders finish within 24 hours, 48 at most. That moves my arrival estimate from Dec 12 to 17 to Dec 13 to 19 for green. For black I allow one more day, Dec 13 to 20, which is my own margin because JLCPCB gives no figure. That is right at the two-week mark.

**Check in the order preview before paying:**

- Each part shows as in stock. If the expander is out, remove it from the BOM and keep it on the DigiKey order.
- Pin 1 of U3 is the pad at file position x = 126.7, y = 82.9: the corner of the chip nearest the XIAO and the rear edge. D1's striped end (cathode) is the pad at x = 188.4, the end pointing toward the XIAO side of the board. Rotation conventions differ between KiCad and JLCPCB for parts on the back; I set the values by the usual conversion rule but could not test them. The preview lets you rotate a part.
- That Economic assembly accepts the bottom side. I believe it takes either side, but the pages I read do not say so.

**Sockets:** JLCPCB does stock the Choc hot-swap socket (C5333465), but only for their Standard assembly, which costs about $35 more in setup and stencil plus per-part fees, and I could not confirm stock. The sockets are the easiest parts on the board to solder, so I left them out.

## 7. Ordering the board now: what changed and what is still a risk

Rev 0.3 removed the three things that depended on having parts in hand:

- **Jacks**: now the Same Sky SJ1-3523N, a catalogue TRS jack whose tip, ring and sleeve pads are named in KiCad's own library footprint for this exact part. The earlier PJ-320A's pin mapping was uncertain. I have not compared the footprint against the datasheet drawing myself.
- **Display**: two headers cover both directions of the common pin order.
- **Power switch**: now a through-hole C&K switch with a 4 mm lever that sticks out about 1.5 mm past the case wall.

Risks that remain. A miss on any of these means a second PCB order, about $40 and a week:

1. **The circuit has not been breadboarded**, and the schematic's automatic electrical check has not been run. The netlist is script-checked against the intended connections, and the circuits are standard ones, but nothing has been powered up.
2. **XIAO battery pads**: their position comes from Seeed's published footprint and has not been checked on a real board. If the two holes are off, the battery can still be wired with two short wires.
3. **Display variants**: a module with VCC and GND swapped would not fit either header.
4. **Jack height**: I could not read the jack's height from its datasheet. If it is nearer 6 mm than 5 mm, the case tray needs to be that much deeper. This affects the case, not the board.
5. **Power switch rating**: 100 mA. Normal use draws far less, but battery charging at the XIAO's higher setting is right at that figure.
6. **Footprints not test-fitted**: the hot-swap socket and XIAO footprints come from community and vendor libraries.

## 8. Not ordered yet

- **Case hardware** (added 2026-12-18, still to be ordered). Details and reasons are in the Hardware table of `case/README.md`.

| Item | Need | Buy |
| --- | --- | --- |
| M2 heat-set inserts | 5 | ruthex RX-M2x4, pack of 70, about $8 to 9 ([ruthex store on Amazon](https://www.amazon.com/stores/ruthex/page/59A519BF-8EDD-479D-8968-5A2149CD8DE0)); or CNC Kitchen M2 x 3 mm |
| M2 x 8 mm flat head (countersunk) screws, black | 5 | [Zoro FHS100208-025P1, 25 for $3.89](https://www.zoro.com/zoro-select-m2-040-socket-head-cap-screw-flat-black-oxide-steel-8-mm-length-25-pk-fhs100208-025p1/i/G3185962), plus a 1.3 mm hex key if you have none |
| Stick-on feet, 8 mm round, about 2 mm tall | 4 | 3M Bumpon SJ5302 or similar |
| Soft foam, 1 to 1.5 mm | 60 x 33 mm | any |

## Rough total

About $85 to 100 for parts, plus $55 to 95 for the PCB with assembly and express shipping, before the other shipping costs and tax.
