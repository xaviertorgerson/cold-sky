<!-- Generated from docs/src/06-benchmarks.md by tools/content.py. Edit the source, not this file. -->

# Against what exists

> Three companies have flown or published compute satellites. This page puts CS-200 beside them on the numbers that decide cost: radiator area, heat per square metre, and kilowatts per tonne.

## The comparison

|  | CS-200 | CS-200 hot-chip | SpaceX AI1 | Google Suncatcher prototype | Starcloud-1 | Space Station |
|---|---|---|---|---|---|---|
| Status | Design | Design | Published design | In orbit since October 2026 | In orbit since November 2025 | Flying |
| Compute | 187 kW | 187 kW | 175 kW average, 250 kW peak | Four TPUs, one at a time | One H100 GPU | None |
| Solar | 250 kW new | 250 kW new | 210 kW | About 1 kW | Not published |  |
| Radiator | 330 m² | 230 m² | 160 m² | Not published | Not published | 422 m² |
| Heat per m² of radiator | 606 W | 870 W | About 1,090 W |  |  | About 166 W |
| Mass | 4.1 t | 3.9 t | Not published | Refrigerator-sized | About 60 kg |  |
| Compute per tonne | 46 kW | 49 kW | About 75 kW |  |  |  |

*AI1 figures as reported by Tom's Hardware and Not a Tesla App. AI1 heat per m² is average compute divided by radiator area.*

## What each one shows

**SpaceX AI1.** The only published design in the same class as CS-200. It carries 160 m² of radiator for 175 kW of average compute [[3]](10-sources.md#s3), with 250 W of electricity per m² of array [[4]](10-sources.md#s4). SpaceX expects to start deploying compute satellites as early as 2028 [[45]](10-sources.md#s45).

**Google Project Suncatcher.** A research prototype built with Planet and launched on 1 October 2026 [[41]](10-sources.md#s41). It carries four TPUs and about 1 kW of solar panels [[42]](10-sources.md#s42), and runs one TPU at a time for about 20 minutes [[43]](10-sources.md#s43). It tests chips in orbit, not radiator scale.

**Starcloud.** Starcloud-1 flew a data-center GPU on a 60 kg satellite in November 2025 [[30]](10-sources.md#s30). Starcloud-2 is announced at 8 kW [[44]](10-sources.md#s44).

**International Space Station.** About 70 kW across 422 m² [[3]](10-sources.md#s3). Its coolant runs cold to keep a crew cabin at room temperature, which is why its radiators look so large.

## Where CS-200 sits

CS-200's radiator carries 606 W per m² in its worst case. AI1 carries about 1,090. The [design page](02-design.md) shows how most of that gap closes with hotter coolant, the cooler attitude and thinner margins.

On mass, AI1 is quoted at about 75 kW per tonne [[4]](10-sources.md#s4). CS-200 reaches 46, or 49 as the hot-chip variant. The difference sits in the solar array and the bus, not the radiator.

Suncatcher and Starcloud-1 sit on the first rung of the [proof ladder](07-proof.md): chips that work in orbit. None of them has yet shown a radiator at full scale.
