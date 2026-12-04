<!-- Generated from docs/src/02-design.md by tools/content.py. Edit the source, not this file. -->

# CS-200: the reference satellite

> One rack-class computer with 187 kW of chips, a solar array to feed it, and a radiator one-third the size of that array. It is sized to launch two or three dozen at a time.


![CS-200 in three-quarter view: two solar wings and two radiator wings](figures/reference.png)

![CS-200 as the Sun sees it: the radiator is a thin line across the solar array](figures/reference_sun_view.png)

## At a glance

| Item | Value |
|---|---|
| Compute | 187 kW, one rack-class computer with 72 GPUs |
| Total electrical load | 200 kW |
| Solar array | 1,000 m², two wings of 45.5 × 11 m. 250 kW new, 200 kW at year 7 |
| Radiator | 330 m², two wings of 27.5 × 6 m, both faces radiating |
| Coolant | 45 °C into the computer, 60 °C out, 3.4 kg/s in two independent loops |
| Orbit | 550 km dawn-dusk sun-synchronous, 97.6° inclination, sunlit 95.1% of the year |
| Design life | 7 years |
| Launch mass | 4.1 t including 10% margin, 46 kW of compute per tonne |
| Per Starship | 24 to 36 satellites, 4.5 to 6.7 MW of compute |

## Layout

The body axes follow the Sun. The solar wings run left and right and face the Sun. The radiator wings run up and down, with their faces parallel to the Sun's rays, so the Sun sees only a 25 mm edge. Seen from the Sun the radiator is a line. Seen from the side it is two wings of 27.5 × 6 m. The satellite measures 97 m across the solar wings and 58 m across the radiator wings.

The computer sits in a 3 m bus at the centre with the pumps and power electronics. Its design point is Nvidia's Kyber Galaxy, the space version of the Vera Rubin NVL72 rack that Nvidia announced with SpaceX on 1 December 2026 [[1]](10-sources.md#s1). Nvidia has not published its mass, power or price. This design assumes the rack's efficient operating point of 187 kW [[2]](10-sources.md#s2) and a mass of 900 kg.

## Power and heat

| Step | Power |
|---|---:|
| Sunlight landing on the array | 1,361 kW |
| Reflected by the array | 136 kW |
| Converted to electricity | 250 kW new, 200 kW at year 7 |
| Radiated by the array itself, from both faces | 1,025 kW |
| Used by the computer | 187 kW |
| Power conversion loss | 5 kW |
| Coolant pumps | 3 kW |
| Avionics and laser links | 3 kW |
| Thrusters, averaged | 2 kW |
| Heat carried to the radiator by the coolant | 200 kW |
| Heat the radiator absorbs from its surroundings at year 7 | 75 kW |
| Radiated by the radiator in the worst case | 275 kW |

The array is 1,000 m² because every watt of compute starts as sunlight at 250 W of electricity per m² [[4]](10-sources.md#s4). The radiator is 330 m² because every watt of compute ends as heat at 45 to 60 °C. The second number is 33% of the first.

## Two ways to fly it

Both attitudes keep the array on the Sun and the radiator edge-on to the Sun. They differ in how the radiator meets Earth and the thin air at 550 km.

| | Low drag (baseline) | Cool |
|---|---|---|
| Radiator and Earth | One face looks straight down | Edge-on to Earth |
| Radiator and airflow | Edge-on | Broadside |
| Heat absorbed from Earth | Highest. This is the sizing case | About 40% lower |
| Heat rejection at year 7 | 222 kW | 248 kW |
| Propellant to hold altitude | 0.4 kg a year | 12 kg a year |

The radiator is sized for the low-drag attitude. The cool attitude is held in reserve. A quarter turn about the Sun line buys 26 kW of rejection.

## Two variants

The baseline feeds the computer 45 °C coolant, the limit published for today's liquid-cooled racks [[2]](10-sources.md#s2). Chips that accept hotter coolant need less radiator, because a hotter surface radiates more. The hot-chip variant assumes 65 °C coolant and flies the radiator edge-on to Earth.

|  | Conservative (baseline) | Hot-chip |
|---|---|---|
| Coolant into the computer | 45 °C | 65 °C |
| Radiator and Earth | One face toward Earth | Edge-on to Earth |
| Radiator area | 330 m² | 230 m² |
| Radiator wings | 27.5 × 6 m | 19.2 × 6 m |
| Heat per m², worst case | 606 W | 870 W |
| Extra propellant over 7 years |  | 82 kg |
| Launch mass | 4.1 t | 3.9 t |
| Compute per tonne | 46 kW | 49 kW |
| Per Starship | 24 to 36 | 25 to 38 |
| Launch price that breaks even | $265 per kg | $309 per kg |

The radiator shrinks by 30%, but the satellite only gets 6% lighter. The radiator is 24% of the launch mass and the solar array is 24%. A lighter array does more for the economics than a smaller radiator.

The hot-chip variant is an option, not the baseline. No maker of a space-rated computer has published a 65 °C inlet limit.

| Coolant into the computer | One face toward Earth | Edge-on to Earth |
|---|---:|---:|
| 45 °C | 328 m² | 293 m² |
| 55 °C | 279 m² | 254 m² |
| 65 °C | 240 m² | 221 m² |
| 75 °C | 209 m² | 194 m² |

*Radiator area for 200 kW at year 7, hot Earth, with the 10% margin and 3% of heat pipes lost.*

## The radiator panel

Each wing is a thin sheet with ammonia heat pipes running across it from a coolant header on the centre line. The sheet carries heat sideways from each pipe and both faces radiate. A white coating keeps reflected and stray sunlight out.

| Build | Radiating sheet | Heat-pipe spacing | Fin efficiency | Mass per m² |
|---|---|---:|---:|---:|
| Proven | Honeycomb panel, 0.5 mm | 110 mm | 92% | 5.1 kg |
| Design | Thin aluminium fin, 0.3 mm | 100 mm | 92% | 3.0 kg |
| Stretch | Graphite fin, 0.12 mm | 120 mm | 93% | 2.4 kg |

*Mass includes the sheet, heat pipes, white coating on both faces, headers, hinges and booms. These are estimates until a panel is built and weighed.*

The design build uses 1,100 heat pipes that carry 182 W each. A micrometeoroid that kills one pipe removes less than 0.1% of the radiator. The sizing assumes 3% are dead by year 7.

## Mass


| Build | Computer | Solar array | Radiator | Bus and everything else | Margin | Total | kW per tonne |
|---|---:|---:|---:|---:|---:|---:|---:|
| Proven parts | 900 | 2,500 | 1,650 | 920 | 597 | 6,567 | 28 |
| Design | 900 | 1,000 | 990 | 830 | 372 | 4,092 | 46 |
| Stretch | 600 | 625 | 792 | 670 | 269 | 2,956 | 63 |
| Hot-chip | 900 | 1,000 | 690 | 912 | 350 | 3,853 | 49 |

*Masses in kg. Proven parts: 100 W/kg array and 5 kg/m² radiator. Design: 250 W/kg and 3.0 kg/m². Stretch: 400 W/kg, 2.4 kg/m² and a 600 kg computer.*

Only the design and stretch builds reach break-even in the [economics](04-economics.md). The proven build shows what today's catalogue parts would weigh.

## Requirements

| ID | Requirement | Verified by |
|---|---|---|
| R-01 | Deliver 187 kW to the computer whenever the satellite is in sunlight, through year 7. | Analysis |
| R-02 | Hold coolant at or below 45 °C into the computer and 60 °C out at full load. | Analysis and test |
| R-03 | Fly a 550 km dawn-dusk sun-synchronous orbit with at least 95% of the year in sunlight. | Analysis |
| R-04 | Solar array: 250 kW when new, 200 kW at year 7. | Test |
| R-05 | Radiator: 330 m2 with both faces radiating. At year 7 the coating emits at least 0.87 and absorbs no more than 0.30 of sunlight. | Test |
| R-06 | Size the radiator for the worst sustained case at year 7, then add 10% area. | Analysis |
| R-07 | Two independent coolant loops. Either loop carries half the load alone. | Test |
| R-08 | Losing any one heat pipe, pump or power string costs no more than 5% of compute. | Analysis |
| R-09 | Ride through the longest shadow pass, 21.6 minutes, with the computer idle and the loop above 20 °C. | Analysis |
| R-10 | Launch mass 4.1 t or less, including 10% margin. | Inspection |
| R-11 | Stow to fit at least 24 satellites in one Starship. | Inspection |
| R-12 | Design life 7 years. Radiation dose and upset rates analysed for the computer as flown. | Analysis and test |
| R-13 | Carry data over laser links to neighbours and the Starlink network. | Demonstration |
| R-14 | Deorbit under thrust at end of life. Decay passively within 5 years if dead. | Analysis |
| R-15 | Hold the radiator within 2° of edge-on to the Sun. | Test |
| R-16 | The computer cuts its own power when coolant reaches 45 °C at the board inlet. | Test |

## Operating modes

| Mode | When | What happens |
|---|---|---|
| Sunlit | 95.1% of the year | Full compute. Coolant 45 °C in, 60 °C out. |
| Shadow pass | Up to 21.6 minutes an orbit, on 99 days a year | Compute idles on the keep-alive battery. A bypass valve holds the loop above 20 °C. |
| Thermal limit | Coolant reaches 45 °C at the board inlet | The computer cuts its power until the loop recovers. |
| Degraded | A pump, a loop or a power string fails | The other half carries on. |
| Safe | Any fault the satellite cannot classify | Sun-pointing, compute off, radio contact only. |
| Disposal | End of life | Thrusters lower the orbit. Wings broadside to the airflow finish the job. |
