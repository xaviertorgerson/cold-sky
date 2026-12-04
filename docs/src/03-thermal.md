# Does the radiator really hold?

> The radiator is sized for its worst sustained day at the end of its life, then made 10% larger. If the model is still wrong, the satellite has two more defences before any chip overheats.

## Every watt the radiator absorbs

<!-- widget:gains -->

<!-- table:gains -->

Earth's infrared glow is {g_earth_share}% of the total. Sunlight in all its forms adds {sun_total} kW at year 7, because the radiator stays edge-on.

Three entries answer common worries.

- **The sunward edges.** The two wings show the Sun {edge_area} m² of edge. With an aged coating that absorbs {g_edges} kW.
- **Pointing error.** Holding the radiator within 2° of edge-on lets the Sun graze one face. The budget is {g_point} kW.
- **Moon, stars and the cold of space.** Under 10 W in total.

Near the sunlit side of each orbit, reflected sunlight rises above its average and adds up to {g_peak} kW more. The coolant's thermal mass absorbs most of that peak, as the orbit plot below shows.

## What shields the radiator

**From the Sun, geometry.** The radiator's faces run parallel to the Sun's rays. The Sun sees {edge_area} m² of edge out of {sh_surface} m² of radiating surface, or {sh_edge_share}%. The white coating turns away 70 to 85% of what does land. Direct sunlight in all its forms comes to {sh_direct} kW at year 7.

**No separate sunshade in the baseline.** A visor strip {sh_visor_w} m wide along each sunward edge would shade both faces against a 2° pointing error and remove most of that {sh_direct} kW. It would save about {sh_area_saved} m² of radiator and add {sh_visor_area} m² of film that has to unfold. The trade is close to even, so the baseline leaves it out. The visor earns its place if pointing turns out worse than planned. At 5° off edge-on the unshaded radiator absorbs {sh_p5} kW of sunlight, and at 10° it absorbs {sh_p10} kW.

**Hiding behind the solar array costs more than it saves.** The back of the array runs near 52 °C and glows at {sh_back} W per m². A radiator tucked into the array's shadow would stare at that glow and absorb about {sh_behind} kW, to avoid {sh_direct} kW of stray sunlight. So the radiator wings stand clear of the array wings, at right angles to them.

**From Earth, attitude.** Earth's infrared is the largest term, and no shade helps. Anything placed between the radiator and Earth also blocks the radiator's view of cold space. Turning the radiator edge-on to Earth is the only shield, and it cuts the Earth term by about 40%.

The optional CubeSat in the appendix is simpler. Its fin sits wholly in the shadow of its own bus.

## From ideal to built

<!-- widget:bridge -->

<!-- table:bridge -->

A new coating, an average Earth and perfect pointing would need {bridge_start} m². Ageing, a hot Earth, stray sunlight, dead heat pipes and a margin for model error bring that to {area_required} m², built as {area} m².

## Three layers before anything overheats

1. **Margin.** The extra 10% of area is worth {margin_deg} °C of coolant temperature. Common practice for actively cooled spacecraft is a heat-load margin of 25% [@handbook]. This design carries less area because it carries the next two layers.
2. **A cooler attitude.** Rolling the radiator edge-on to Earth adds {cap_edge_gain} kW of rejection for {drag_face_prop} kg of propellant a year.
3. **Throttle.** Rejection changes by {per_deg}% for each degree of coolant temperature. The computer watches its inlet and cuts power at 45 °C. A chip that draws less makes less heat within seconds.

The first layer costs mass. The second costs propellant. The third costs compute. None of them risks the hardware.

## If several inputs are wrong at once

<!-- widget:montecarlo -->

The model was run {mc_n} times at year 7 with nine inputs drawn at random from the ranges below. In {mc_ok}% of runs the radiator holds the full {load_kw} kW at 45 °C. In the rest the computer throttles, by {mc_throttle}% in the median case and {mc_worst}% in the worst run.

<!-- table:mc-inputs -->

The ranges are this project's assumptions. A thermal-vacuum test of a full-size wing section replaces them with measurements. That test heads the [open list](page:open).

## Through the worst orbit of the year

<!-- widget:transient -->

Around the June solstice the orbit dips into Earth's shadow for {ecl_max} minutes. The computer idles, the loop cools to its 20 °C floor and the bypass valve holds it there. Back in sunlight the computer restarts at once on cool coolant, and the loop warms to its working temperature in about {tr_recover_min} minutes.

With the margin intact the coolant peaks at {tr_intact_max} °C. With every margin used up it peaks at {tr_used_max} °C when reflected sunlight is strongest, and the computer throttles by a few percent for a few minutes.

## Power is the other limit

<!-- widget:powerlife -->

The solar array fades by {fade}% a year. In the last July of the mission, when Earth is farthest from the Sun, the array delivers {eol_july} kW against a {load_kw} kW load and compute dips to {worst_avail}%. Averaged over seven years the computer gets {life_avail}% of the power it asks for. At end of life the array is the tighter limit. The radiator still has margin.

## What a new coating gives back

A new radiator rejects {cap_new} kW, which matches the new array's output. Under the design load of {load_kw} kW it runs the loop {cooler_new} °C cooler than the limit. Flight samples of zinc-oxide white coatings changed little after years in orbit [@misse], so the year-7 figures here lean pessimistic.
