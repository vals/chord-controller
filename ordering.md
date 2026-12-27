# Chord controller: ordering checklist

Prepared 2026-12-06 for the first build; prices, stock and dates are from then. This page has everything needed to place the orders for one small battery-powered MIDI controller: a custom circuit board and the parts that go on it. You do not need to know the project. Follow the steps in order; each takes a few minutes.

**Timing:** the first build aimed to have everything within two weeks. Place all orders on the same day if you can, and pick the shipping option named for each. The board (order 6) is the slowest, so place it first.

**You need from Valentine before starting:** the delivery address and how to pay. Nothing else: every part, variant and colour is fixed below.

## The files you need

| File | Use |
| --- | --- |
| [`parts-list.md`](parts-list.md) | The exact items, part numbers, quantities, links and prices for every order. The section numbers below refer to it |
| [`kicad/gerbers/chord-controller-rev0.3-gerbers.zip`](kicad/gerbers/chord-controller-rev0.3-gerbers.zip) | Board design to upload at JLCPCB. Upload the zip as it is, do not unpack it |
| [`kicad/jlcpcb/bom.csv`](kicad/jlcpcb/bom.csv) | List of parts JLCPCB solders on (upload when asked for the BOM) |
| [`kicad/jlcpcb/cpl.csv`](kicad/jlcpcb/cpl.csv) | Positions of those parts (upload when asked for the CPL or pick-and-place file) |
| [`kicad/board-front.png`](kicad/board-front.png), [`kicad/board-back.png`](kicad/board-back.png) | Pictures of the board, for comparing with JLCPCB's preview |

## The orders

| # | Shop | What | Shipping to choose | Rough cost before shipping |
| --- | --- | --- | --- | --- |
| 6 | jlcpcb.com | Circuit board, black, with small parts soldered on | DHL Express or FedEx | $35 to 65 |
| 1 | digikey.com | Chip, jacks, switch, connector, LED | Any 2 to 3 day option | about $12 |
| 2 | splitkb.com (Netherlands) | Key switches, sockets, keycaps | **FedEx Priority** | about EUR 31 |
| 3 | adafruit.com | Rotary encoder, knob, battery | **UPS**, not USPS | about $18 |
| 4 | robotshop.com | Microcontroller board | Fastest offered | $11 to 23 |
| 5 | Amazon or similar | Small display | Standard | $3 to 10 |
| 7 | Zoro, Amazon | Screws, inserts, feet and foam for the case | Standard | about $20 |

### Order 6: the circuit board at JLCPCB (do this first)

1. Go to jlcpcb.com, start an order, and upload `kicad/gerbers/chord-controller-rev0.3-gerbers.zip`. The site should read the size as about 136 x 70 mm and 2 layers.
2. Set these options and leave everything else at its default:

   | Option | Value |
   | --- | --- |
   | Base material | FR-4 |
   | Layers | 2 |
   | PCB quantity | 5 |
   | PCB thickness | 1.6 mm |
   | PCB colour | **Black** |
   | Surface finish | **HASL (lead free)** |
   | Copper weight | 1 oz |

3. Turn on **PCB Assembly** and set:

   | Option | Value |
   | --- | --- |
   | PCBA type | **Economic** |
   | Assembly side | **Bottom side** |
   | PCBA quantity | 2 (if the page only offers 5, take 5) |
   | Confirm parts placement | Yes |

4. When asked, upload `kicad/jlcpcb/bom.csv` and `kicad/jlcpcb/cpl.csv`.
5. **Check before paying:**
   - The parts list shows 8 lines, all matched and in stock: C47023, C17634, C17415, C17557, C17513, C17673, C49678, C81598. If one is out of stock, stop and ask Valentine. Do not accept a substitute for C47023.
   - The preview shows 11 parts sitting on their pads on the back of the board, all in the rear half, none floating off to the side or mirrored. If they are off the board or mirrored, stop and ask Valentine.
   - If the site refuses "Economic" with "Bottom side", or refuses black, stop and ask Valentine rather than switching to "Standard", which costs much more.
   - Note the build time shown. If black adds more than 2 days over green, ask Valentine whether to switch to green.
   - Two orientation checks in the preview that Valentine or the designer should confirm if you are unsure: the large chip U3 has its pin 1 dot at the corner nearest the long narrow module outline and the rear edge; the diode D1 has its stripe on the end pointing the same way. A screenshot of the preview sent to Valentine is enough.
6. Shipping: **DHL Express or FedEx**, not an economy option. Import charges are added at checkout; that is expected.

### Order 1: DigiKey

Order the five rows in `parts-list.md` section 1 with the quantities shown. Search by the part number in the table. Ignore the paragraph "Only if you skip JLCPCB assembly".

Check before paying: every line says in stock and ships immediately. If the jack SJ1-3523N or the switch OS102011MA1QN1 is not in stock, stop and ask; other parts do not fit the board.

### Order 2: splitkb

Order the three rows in the first table of `parts-list.md` section 2. The variants matter:

- Switches: **Twilight (linear / 35gf)**, 2 packs of 10.
- Sockets: **Choc / Black**, 1 pack of 50. It must say Choc, not MX.
- Keycaps: blank MBK, 1u, **black**, 2 packs of 10.

Choose **FedEx Priority**. Customs charges may be billed separately on delivery.

**If any item is out of stock, or checkout shows delivery later than you can wait:** use the "North America alternative" table in the same section instead (keeb.io for switches and keycaps, keebmaker for sockets). Take black keycaps there too. Those switches are not the quiet kind; Valentine has agreed that is acceptable as a stand-in.

### Order 3: Adafruit

Three items, 1 piece each: product **377** (Rotary Encoder + Extras), product **5527** (Anodized Aluminum Machined Knob, **Black**, 20mm Diameter), and product **258** (lithium polymer battery 3.7 V 1200 mAh). If the black knob is sold out, take the same knob in silver (search "Anodized Aluminum Machined Knob 20mm"). Choose **UPS**; the site warns that USPS orders are delayed. Batteries can restrict the shipping methods offered; take the fastest ground or UPS option available.

### Order 4: RobotShop

Seeed Studio **XIAO nRF52840 Plus**, Seeed part number 102010672, 2 pieces (one spare). It must be the "Plus". Not "Sense Plus", and not the plain "XIAO nRF52840". If delivery is more than a week out, buy the same Seeed part number from Mouser, DigiKey or Amazon instead.

### Order 5: display

A generic **0.91 inch OLED module, 128 x 32, SSD1306, I2C, 4 pins**. Buy a multi-pack. In the listing photo, the four pins must be labelled in the order **GND, VCC, SCL (or SCK), SDA**, read in either direction. Do not buy one where VCC comes before GND at the end of the row.

### Order 7: case hardware

Screws, threaded inserts, stick-on feet and foam for the printed case. They are in `parts-list.md` section 8.

## After ordering

Send Valentine the order confirmations with the expected delivery dates. Flag anything that is due later than expected the same day.

## Things this package could not confirm

Prices and stock were read from shop pages on or before 2026-12-06 where possible; several are estimates, marked in `parts-list.md`. JLCPCB's part stock and prices could not be read in advance, which is why step 5 of order 6 matters.
