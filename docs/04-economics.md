<!-- Generated from docs/src/04-economics.md by tools/content.py. Edit the source, not this file. -->

# Against a data center on the ground

> The chips cost the same wherever they run. The contest is over everything else: a building, a power plant and a cooling plant on one side, a satellite and its launch on the other.

## The ground bill

Morgan Stanley puts the cost of a Rubin-era data center outside the racks at $16 to $19 million per MW [[6]](10-sources.md#s6). This model uses $17,500 per kW, spreads it over a 14-year facility life and adds $900 per kW a year to run it [[7]](10-sources.md#s7). That comes to $2,150 per kW of compute per year.

For one 187 kW computer over seven years the ground bill is $2.81 million.

## The orbit bill

A satellite replaces the building, the power plant and the cooling plant. Its bill has three lines.

- **The satellite** without its computer, priced per kg.
- **The launch**, priced per kg of everything.
- **Time in shadow.** The orbit is sunlit 95.1% of the year. The chips sit idle for the rest, charged here as 5% of the rack price, or $294,500.

Orbit wins when the first two lines fit inside $2.52 million.


## Today and at break-even

| | Today | At break-even |
|---|---|---|
| Building the satellite, without computer | $1,000 per kg, assumed | $450 per kg |
| Launch | $600 to $900 per kg | $265 per kg |
| One Starship flight | $90 million | $26 to $40 million |
| Orbit bill for one satellite | $5.9 to $7.2 million | $2.81 million |
| Against the ground bill | 2.1 to 2.5 times higher | Equal |

Today's launch price is the Starship contract price in a customer filing, $90 million, divided by 100 to 150 t [[10]](10-sources.md#s10). The build target matches an analyst model of Starlink satellites built in volume [[11]](10-sources.md#s11).

At today's prices the reference design costs more than twice the ground bill. It breaks even when launch falls to about $265 per kg and the satellite is built the way Starlinks are.

## What moves the answer

| Case | Launch price that breaks even |
|---|---:|
| Design: 7-year life | $265 per kg |
| 5-year life | $68 per kg |
| 10-year life | $560 per kg |
| Ground build cost up 50% | $465 per kg |
| Stretch mass, 3.0 t | $494 per kg |
| Proven parts mass, 6.6 t | never |
| Build at $1,000/kg | never |
| Build at $300/kg | $382 per kg |

*Build cost $450 per kg of satellite without computer unless the row says otherwise.*

Life matters most. A satellite that lasts five years needs launch at $68 per kg. One that lasts ten can pay $560. Mass is next. The stretch build breaks even at $494 per kg.

## One gigawatt, two ways

One satellite is the unit. The decision is made at fleet scale. One gigawatt of compute takes 5,348 CS-200 satellites, 21,884 t of launch mass and 149 to 223 Starship flights.


| Variant | Satellites | Launch mass | Starship flights | Orbit, everything but chips, today | Launch price that breaks even |
|---|---:|---:|---|---|---|
| Conservative | 5,348 | 21,884 t | 149 to 223 | $32 to $38 billion | $265 per kg |
| Hot-chip | 5,348 | 20,604 t | 141 to 214 | $30 to $36 billion | $309 per kg |
| Ground |  |  |  | $15.1 billion |  |

*One gigawatt of compute for seven years. Chips add $31.5 billion on either side.*

Chips cost the same on both sides, $31.5 billion per gigawatt at the assumed rack price. They are more than half the bill either way. The contest is over the rest: $15.1 billion on the ground over seven years, against $32 to $38 billion in orbit at today's prices.

xAI's Colossus 2 held 1,246 MW of IT load in November 2026, about 20 months after work began, at a cost near $47 billion [[8]](10-sources.md#s8). Matching it takes 6,664 CS-200 satellites.

## Learning curve

The break-even build cost of $450 per kg is a volume price. Aerospace production usually gets cheaper by 10 to 20% each time cumulative output doubles. This model assumes 15%, anchored so that the 2,000th satellite costs $450 per kg.

| Satellite number | Build cost per kg, without computer |
|---|---:|
| 1 | $2,674 |
| 10 | $1,559 |
| 100 | $908 |
| 1,000 | $529 |
| 2,000 | $450 |
| 5,348 | $357 |
| 10,000 | $309 |
| 50,000 | $212 |

*15% cheaper each time cumulative output doubles. An assumption, anchored at $450 per kg for the 2,000th satellite.*

On that curve the first satellite costs $2,674 per kg, the 1,000th $529 and the 10,000th $309. Averaged over the first gigawatt the build cost is $467 per kg, close to the target. The first few hundred satellites are the expensive ones. Somebody has to pay for them before the fleet pays back.

## Launch cadence and production

At 223 flights per gigawatt, a Starship a week takes 4.3 years to deliver one gigawatt. Three a week takes 1.5 years.

SpaceX builds Starlink satellites at about 70 a week, roughly 3,640 a year, according to its IPO filing [[39]](10-sources.md#s39). At that count the first gigawatt of CS-200s takes 1.5 years of production. Each CS-200 is several times heavier than a Starlink, so the line would need to grow.

## What the model leaves out

Ground sites face limits that a price per kW hides. Morgan Stanley projects a US power shortfall of 33 to 43 GW by 2028 [[6]](10-sources.md#s6). Colossus 2 runs partly on its own gas turbines and has drawn permit appeals and lawsuits [[9]](10-sources.md#s9). Orbit has no neighbours, uses no water and waits in no grid queue.

Orbit has its own limits. Nothing can be repaired. Launch cadence has to reach hundreds of Starship flights. Debris rules tighten. Every figure above rests on a launch price that no one has yet paid.

One upside is left out on purpose. A compute satellite that is also a node in the Starlink network sits one laser hop from its users, which suits inference more than training.
