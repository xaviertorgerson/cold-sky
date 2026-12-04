# Against what exists

> Three companies have flown or published compute satellites. This page puts CS-200 beside them on the numbers that decide cost: radiator area, heat per square metre, and kilowatts per tonne.

## The comparison

<!-- table:bench -->

## What each one shows

**SpaceX AI1.** The only published design in the same class as CS-200. It carries 160 m² of radiator for 175 kW of average compute [@spacex-ai1], with 250 W of electricity per m² of array [@spacex-starmind]. SpaceX expects to start deploying compute satellites as early as 2028 [@opb-2028].

**Google Project Suncatcher.** A research prototype built with Planet and launched on 1 October 2026 [@suncatcher-proto]. It carries four TPUs and about 1 kW of solar panels [@suncatcher-gcn], and runs one TPU at a time for about 20 minutes [@suncatcher-tc]. It tests chips in orbit, not radiator scale.

**Starcloud.** Starcloud-1 flew a data-center GPU on a 60 kg satellite in November 2025 [@starcloud-1]. Starcloud-2 is announced at 8 kW [@starcloud-2].

**International Space Station.** About 70 kW across 422 m² [@spacex-ai1]. Its coolant runs cold to keep a crew cabin at room temperature, which is why its radiators look so large.

## Where CS-200 sits

CS-200's radiator carries {flux_design} W per m² in its worst case. AI1 carries about 1,090. The [design page](page:design) shows how most of that gap closes with hotter coolant, the cooler attitude and thinner margins.

On mass, AI1 is quoted at about 75 kW per tonne [@spacex-starmind]. CS-200 reaches {kwt_design}, or {hot_kwt} as the hot-chip variant. The difference sits in the solar array and the bus, not the radiator.

Suncatcher and Starcloud-1 sit on the first rung of the [proof ladder](page:proof): chips that work in orbit. None of them has yet shown a radiator at full scale.
