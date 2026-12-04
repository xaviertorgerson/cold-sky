<!-- Generated from docs/src/07-proof.md by tools/content.py. Edit the source, not this file. -->

# The proof ladder

> Each step retires a named risk before money goes into the next. The cheapest and most convincing step happens on the ground.

## Four steps

| Step | What it retires | Estimated cost | Time |
|---|---|---|---|
| 1. Radiator wing section in a vacuum chamber | Panel mass of 3 kg per m², fin efficiency, the radiation model | $3 to $8 million | 12 to 18 months |
| 2. A few kilowatts in orbit | Pumped loop in weightlessness, coating ageing, radiation on data-center chips, edge-on pointing, hot coolant | $25 to $60 million with launch | 2 to 3 years |
| 3. First CS-200s | Wing deployment, rack-class computer in orbit, laser links, real fade rates | $60 to $150 million each | 3 to 4 years |
| 4. Production | Build and launch prices | See economics | From year 4 or 5 |

All costs on this page are this project's estimates.

## Step 1. One radiator wing section, in a vacuum chamber

Build one 6 × 5.5 m section of the flight radiator: thin sheet, embedded heat pipes, coolant header, white coating on both faces. Weigh it. Then run it in a large thermal-vacuum chamber against a cold shroud, with heaters standing in for the chips and lamps standing in for Earth's glow.

It answers the two questions the whole design hangs on. Does a real panel weigh 3 kg per m²? Does it reject the heat the model predicts? Open items O-01 and O-06 close here.

## Step 2. A few kilowatts in orbit

A satellite of 150 to 300 kg, or a payload hosted on someone else's satellite, carrying 5 kW of data-center chips on a pumped coolant loop. It needs about 9 m² of radiator and 28 m² of solar array, both cut from the flight designs.

It retires what a ground test cannot: a pumped loop in weightlessness, coating ageing in sunlight and atomic oxygen, radiation on real data-center chips, and holding a radiator edge-on with large panels attached. It can also run the hot-coolant test the hot-chip variant needs. Starcloud's announced 8 kW Starcloud-2 [[44]](10-sources.md#s44) is a step of this size.

## Step 3. The first CS-200s

Two to four production satellites on one Starship flight. They prove the 27.5 m and 45.5 m wings deploy, the rack-class computer runs in orbit, and the laser link to the network works. Their fade over the first year sets the real design life.

## Step 4. Production

Break-even needs satellites built at $450 per kg and launched at about $265 per kg. The [economics](04-economics.md) page shows the fleet numbers.

## An optional first flight

A 16U CubeSat can check the radiator's heat per square metre in orbit for about $0.89 to $1.10 million. It is cheap and quick, but it tests a solid plate rather than the flight panel, and 70 W of edge chips rather than a data-center computer. It stays in the repository as an option, with full CAD, parts list and build guide in `docs/appendix-pathfinder.md` and `docs/appendix-build.md`.


