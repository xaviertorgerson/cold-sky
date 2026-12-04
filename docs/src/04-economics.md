# Against a data center on the ground

> The chips cost the same wherever they run. The contest is over everything else: a building, a power plant and a cooling plant on one side, a satellite and its launch on the other.

## The ground bill

Morgan Stanley puts the cost of a Rubin-era data center outside the racks at $16 to $19 million per MW [@ms-49b]. This model uses $17,500 per kW, spreads it over a 14-year facility life and adds $900 per kW a year to run it [@epoch-cost]. That comes to ${G} per kW of compute per year.

For one {compute_kw} kW computer over seven years the ground bill is {ground7}.

## The orbit bill

A satellite replaces the building, the power plant and the cooling plant. Its bill has three lines.

- **The satellite** without its computer, priced per kg.
- **The launch**, priced per kg of everything.
- **Time in shadow.** The orbit is sunlit {sunlit}% of the year. The chips sit idle for the rest, charged here as 5% of the rack price, or {penalty}.

Orbit wins when the first two lines fit inside {budget}.

<!-- widget:breakeven -->

## Today and at break-even

| | Today | At break-even |
|---|---|---|
| Building the satellite, without computer | $1,000 per kg, assumed | $450 per kg |
| Launch | $600 to $900 per kg | ${L_be} per kg |
| One Starship flight | $90 million | ${flight_lo} to ${flight_hi} million |
| Orbit bill for one satellite | ${today_lo} to ${today_hi} million | {ground7} |
| Against the ground bill | {today_ratio_lo} to {today_ratio_hi} times higher | Equal |

Today's launch price is the Starship contract price in a customer filing, $90 million, divided by 100 to 150 t [@fool-starship]. The build target matches an analyst model of Starlink satellites built in volume [@starlink-econ].

At today's prices the reference design costs more than twice the ground bill. It breaks even when launch falls to about ${L_be} per kg and the satellite is built the way Starlinks are.

## What moves the answer

<!-- table:sensitivity -->

Life matters most. A satellite that lasts five years needs launch at ${L5} per kg. One that lasts ten can pay ${L10}. Mass is next. The stretch build breaks even at ${Lstretch} per kg.

## One gigawatt, two ways

One satellite is the unit. The decision is made at fleet scale. One gigawatt of compute takes {gw_n} CS-200 satellites, {gw_t} t of launch mass and {gw_fl_lo} to {gw_fl_hi} Starship flights.

<!-- widget:fleet -->

<!-- table:gw -->

Chips cost the same on both sides, ${gw_chips} billion per gigawatt at the assumed rack price. They are more than half the bill either way. The contest is over the rest: ${gw_ground} billion on the ground over seven years, against ${gw_today_lo} to ${gw_today_hi} billion in orbit at today's prices.

xAI's Colossus 2 held 1,246 MW of IT load in November 2026, about 20 months after work began, at a cost near $47 billion [@epoch-colossus2]. Matching it takes {c2_sats} CS-200 satellites.

## Learning curve

The break-even build cost of $450 per kg is a volume price. Aerospace production usually gets cheaper by 10 to 20% each time cumulative output doubles. This model assumes 15%, anchored so that the 2,000th satellite costs $450 per kg.

<!-- table:learning -->

On that curve the first satellite costs ${lc_first} per kg, the 1,000th ${lc_1000} and the 10,000th ${lc_10000}. Averaged over the first gigawatt the build cost is ${lc_avg} per kg, close to the target. The first few hundred satellites are the expensive ones. Somebody has to pay for them before the fleet pays back.

## Launch cadence and production

At {gw_fl_hi} flights per gigawatt, a Starship a week takes {gw_years_52} years to deliver one gigawatt. Three a week takes {gw_years_150} years.

SpaceX builds Starlink satellites at about 70 a week, roughly 3,640 a year, according to its IPO filing [@geekwire-s1]. At that count the first gigawatt of CS-200s takes {gw_years_prod} years of production. Each CS-200 is several times heavier than a Starlink, so the line would need to grow.

## What the model leaves out

Ground sites face limits that a price per kW hides. Morgan Stanley projects a US power shortfall of 33 to 43 GW by 2028 [@ms-49b]. Colossus 2 runs partly on its own gas turbines and has drawn permit appeals and lawsuits [@mississippi]. Orbit has no neighbours, uses no water and waits in no grid queue.

Orbit has its own limits. Nothing can be repaired. Launch cadence has to reach hundreds of Starship flights. Debris rules tighten. Every figure above rests on a launch price that no one has yet paid.

One upside is left out on purpose. A compute satellite that is also a node in the Starlink network sits one laser hop from its users, which suits inference more than training.
