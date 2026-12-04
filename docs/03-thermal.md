<!-- Generated from docs/src/03-thermal.md by tools/content.py. Edit the source, not this file. -->

# Does the radiator really hold?

> The radiator is sized for its worst sustained day at the end of its life, then made 10% larger. If the model is still wrong, the satellite has two more defences before any chip overheats.

## Every watt the radiator absorbs


| Source | New coating | Year 7 |
|---|---:|---:|
| Earth infrared | 65.4 kW | 63.3 kW |
| Sunlight reflected by Earth | 2.8 kW | 5.6 kW |
| Direct Sun, pointing error | 2.4 kW | 4.7 kW |
| Scatter off the solar array | 0.5 kW | 0.9 kW |
| Sunward edges | 0.3 kW | 0.6 kW |
| Width of the Sun's disc | 0.1 kW | 0.3 kW |
| Moon, stars, deep space | under 0.01 kW | under 0.01 kW |
| Total, sustained | 71.5 kW | 75.3 kW |
| Extra while reflected sunlight peaks | 6 kW | 12 kW |

*330 m² of panel, hot Earth (260 W/m²), one face toward Earth.*

Earth's infrared glow is 84% of the total. Sunlight in all its forms adds 12 kW at year 7, because the radiator stays edge-on.

Three entries answer common worries.

- **The sunward edges.** The two wings show the Sun 1.4 m² of edge. With an aged coating that absorbs 0.6 kW.
- **Pointing error.** Holding the radiator within 2° of edge-on lets the Sun graze one face. The budget is 4.7 kW.
- **Moon, stars and the cold of space.** Under 10 W in total.

Near the sunlit side of each orbit, reflected sunlight rises above its average and adds up to 12 kW more. The coolant's thermal mass absorbs most of that peak, as the orbit plot below shows.

## What shields the radiator

**From the Sun, geometry.** The radiator's faces run parallel to the Sun's rays. The Sun sees 1.4 m² of edge out of 660 m² of radiating surface, or 0.2%. The white coating turns away 70 to 85% of what does land. Direct sunlight in all its forms comes to 5.5 kW at year 7.

**No separate sunshade in the baseline.** A visor strip 0.42 m wide along each sunward edge would shade both faces against a 2° pointing error and remove most of that 5.5 kW. It would save about 8 m² of radiator and add 23 m² of film that has to unfold. The trade is close to even, so the baseline leaves it out. The visor earns its place if pointing turns out worse than planned. At 5° off edge-on the unshaded radiator absorbs 12 kW of sunlight, and at 10° it absorbs 23 kW.

**Hiding behind the solar array costs more than it saves.** The back of the array runs near 52 °C and glows at 539 W per m². A radiator tucked into the array's shadow would stare at that glow and absorb about 83 kW, to avoid 5.5 kW of stray sunlight. So the radiator wings stand clear of the array wings, at right angles to them.

**From Earth, attitude.** Earth's infrared is the largest term, and no shade helps. Anything placed between the radiator and Earth also blocks the radiator's view of cold space. Turning the radiator edge-on to Earth is the only shield, and it cuts the Earth term by about 40%.

The optional CubeSat in the appendix is simpler. Its fin sits wholly in the shadow of its own bus.

## From ideal to built


| Step | Change | Running total |
|---|---:|---:|
| New coating, mean Earth, perfect pointing | 263 m² | 263 m² |
| Coating emits less with age | +9.2 m² | 272 m² |
| Hot Earth below | +6.4 m² | 278 m² |
| Aged coating absorbs more reflected sunlight | +2.8 m² | 281 m² |
| Pointing error, stray and edge sunlight | +8.0 m² | 289 m² |
| 3% of heat pipes lost | +8.9 m² | 298 m² |
| 10% margin for model error | +29.8 m² | 328 m² |
| Rounding | +2.3 m² | 330 m² |

A new coating, an average Earth and perfect pointing would need 263 m². Ageing, a hot Earth, stray sunlight, dead heat pipes and a margin for model error bring that to 328 m², built as 330 m².

## Three layers before anything overheats

1. **Margin.** The extra 10% of area is worth 6 °C of coolant temperature. Common practice for actively cooled spacecraft is a heat-load margin of 25% [[36]](10-sources.md#s36). This design carries less area because it carries the next two layers.
2. **A cooler attitude.** Rolling the radiator edge-on to Earth adds 26 kW of rejection for 12 kg of propellant a year.
3. **Throttle.** Rejection changes by 1.7% for each degree of coolant temperature. The computer watches its inlet and cuts power at 45 °C. A chip that draws less makes less heat within seconds.

The first layer costs mass. The second costs propellant. The third costs compute. None of them risks the hardware.

## If several inputs are wrong at once


The model was run 40,000 times at year 7 with nine inputs drawn at random from the ranges below. In 97.5% of runs the radiator holds the full 200 kW at 45 °C. In the rest the computer throttles, by 1.7% in the median case and 12% in the worst run.

| Input | Range sampled | Effect on capacity |
|---|---|---|
| Model error multiplier | normal, ±4% (1 σ) | strong |
| Fin efficiency | normal, 0.92 ± 0.02 | strong |
| View to space | normal, 0.95 ± 0.015 | moderate |
| Emissivity at year 7 | normal, 0.87 ± 0.015 | moderate |
| Earth infrared | uniform, 237 to 265 W/m² | weak |
| Solar absorptance at year 7 | uniform, 0.20 to 0.40 | weak |
| Coolant-to-surface drop | normal, 4 ± 1 K | moderate |
| Heat pipes lost | uniform, 0 to 5% | moderate |
| Pointing error | 0.5° plus half-normal, 1° (1 σ) | weak |

The ranges are this project's assumptions. A thermal-vacuum test of a full-size wing section replaces them with measurements. That test heads the [open list](09-open.md).

## Through the worst orbit of the year


Around the June solstice the orbit dips into Earth's shadow for 21.6 minutes. The computer idles, the loop cools to its 20 °C floor and the bypass valve holds it there. Back in sunlight the computer restarts at once on cool coolant, and the loop warms to its working temperature in about 25 minutes.

With the margin intact the coolant peaks at 42 °C. With every margin used up it peaks at 47 °C when reflected sunlight is strongest, and the computer throttles by a few percent for a few minutes.

## Power is the other limit


The solar array fades by 3.1% a year. In the last July of the mission, when Earth is farthest from the Sun, the array delivers 196 kW against a 200 kW load and compute dips to 98%. Averaged over seven years the computer gets 99.93% of the power it asks for. At end of life the array is the tighter limit. The radiator still has margin.

## What a new coating gives back

A new radiator rejects 249 kW, which matches the new array's output. Under the design load of 200 kW it runs the loop 13 °C cooler than the limit. Flight samples of zinc-oxide white coatings changed little after years in orbit [[35]](10-sources.md#s35), so the year-7 figures here lean pessimistic.
