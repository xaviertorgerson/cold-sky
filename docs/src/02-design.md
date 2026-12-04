# CS-200: the reference satellite

> One rack-class computer with {compute_kw} kW of chips, a solar array to feed it, and a radiator one-third the size of that array. It is sized to launch two or three dozen at a time.

<!-- widget:viewer-reference -->

![CS-200 in three-quarter view: two solar wings and two radiator wings](figures/reference.png)

![CS-200 as the Sun sees it: the radiator is a thin line across the solar array](figures/reference_sun_view.png)

## At a glance

<!-- table:glance -->

## Layout

The body axes follow the Sun. The solar wings run left and right and face the Sun. The radiator wings run up and down, with their faces parallel to the Sun's rays, so the Sun sees only a 25 mm edge. Seen from the Sun the radiator is a line. Seen from the side it is two wings of {wing_len} × {wing_w} m. The satellite measures {array_span} m across the solar wings and {rad_span} m across the radiator wings.

The computer sits in a 3 m bus at the centre with the pumps and power electronics. Its design point is Nvidia's Kyber Galaxy, the space version of the Vera Rubin NVL72 rack that Nvidia announced with SpaceX on 1 December 2026 [@nvidia-kyber]. Nvidia has not published its mass, power or price. This design assumes the rack's efficient operating point of {compute_kw} kW [@lenovo-nvl72] and a mass of 900 kg.

## Power and heat

<!-- table:flow -->

The array is {array_area} m² because every watt of compute starts as sunlight at 250 W of electricity per m² [@spacex-starmind]. The radiator is {area} m² because every watt of compute ends as heat at 45 to 60 °C. The second number is {area_ratio_pct}% of the first.

## Two ways to fly it

Both attitudes keep the array on the Sun and the radiator edge-on to the Sun. They differ in how the radiator meets Earth and the thin air at 550 km.

| | Low drag (baseline) | Cool |
|---|---|---|
| Radiator and Earth | One face looks straight down | Edge-on to Earth |
| Radiator and airflow | Edge-on | Broadside |
| Heat absorbed from Earth | Highest. This is the sizing case | About 40% lower |
| Heat rejection at year 7 | {cap_design} kW | {cap_edge} kW |
| Propellant to hold altitude | {drag_edge_prop} kg a year | {drag_face_prop} kg a year |

The radiator is sized for the low-drag attitude. The cool attitude is held in reserve. A quarter turn about the Sun line buys {cap_edge_gain} kW of rejection.

## Two variants

The baseline feeds the computer 45 °C coolant, the limit published for today's liquid-cooled racks [@lenovo-nvl72]. Chips that accept hotter coolant need less radiator, because a hotter surface radiates more. The hot-chip variant assumes {hot_tc} °C coolant and flies the radiator edge-on to Earth.

<!-- table:variants -->

The radiator shrinks by {hot_area_cut}%, but the satellite only gets {hot_mass_cut}% lighter. The radiator is {rad_share}% of the launch mass and the solar array is {array_share}%. A lighter array does more for the economics than a smaller radiator.

The hot-chip variant is an option, not the baseline. No maker of a space-rated computer has published a {hot_tc} °C inlet limit.

<!-- table:coolant-grid -->

## The radiator panel

Each wing is a thin sheet with ammonia heat pipes running across it from a coolant header on the centre line. The sheet carries heat sideways from each pipe and both faces radiate. A white coating keeps reflected and stray sunlight out.

<!-- table:panel -->

The design build uses {pipes} heat pipes that carry {pipe_w} W each. A micrometeoroid that kills one pipe removes less than 0.1% of the radiator. The sizing assumes 3% are dead by year 7.

## Mass

<!-- widget:mass -->

<!-- table:mass -->

Only the design and stretch builds reach break-even in the [economics](page:economics). The proven build shows what today's catalogue parts would weigh.

## Requirements

<!-- table:req-ref -->

## Operating modes

| Mode | When | What happens |
|---|---|---|
| Sunlit | {sunlit}% of the year | Full compute. Coolant 45 °C in, 60 °C out. |
| Shadow pass | Up to {ecl_max} minutes an orbit, on {ecl_days} days a year | Compute idles on the keep-alive battery. A bypass valve holds the loop above 20 °C. |
| Thermal limit | Coolant reaches 45 °C at the board inlet | The computer cuts its power until the loop recovers. |
| Degraded | A pump, a loop or a power string fails | The other half carries on. |
| Safe | Any fault the satellite cannot classify | Sun-pointing, compute off, radio contact only. |
| Disposal | End of life | Thrusters lower the orbit. Wings broadside to the airflow finish the job. |
