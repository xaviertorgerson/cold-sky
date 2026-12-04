<!-- Generated from docs/src/05-outlook.md by tools/content.py. Edit the source, not this file. -->

# When could orbit win?

> Four things decide it: the price of launch, the cost of building satellites, their mass, and what happens to costs on the ground. This page lets you set each one.

## Scenarios, with the caveat first

These curves are scenarios drawn for this project. They are anchored where sources exist and are guesses where none do. None of them is a forecast.


## What the scenarios assume

| Driver | Scenario | Path |
|---|---|---|
| Launch, $ per kg | Contract price holds | 2027: 750; 2031: 750; 2040: 400 |
| Launch, $ per kg | Learning curve | 2027: 750; 2035: 200; 2040: 130 |
| Launch, $ per kg | SpaceX goal | 2027: 600; 2029: 265; 2033: 130; 2040: 100 |
| Build, $ per kg without computer | Slow | 2027: 1,000; 2040: 650 |
| Build, $ per kg without computer | Starlink-like | 2027: 1,000; 2031: 450; 2040: 320 |
| Mass, kg per kW of compute | Design mass | 2027: 21.9; 2040: 21.9 |
| Mass, kg per kW of compute | Improving | 2027: 21.9; 2034: 15.8; 2040: 13.3 |
| Ground build cost, $ per kW | Flat | 2027: 17,500; 2040: 17,500 |
| Ground build cost, $ per kW | Up 5% a year | 2027: 17,500; 2040: 33,000 |
| Ground build cost, $ per kW | Up 10% a year | 2027: 17,500; 2040: 60,400 |

The launch scenarios start from the $90 million Starship contract price [[10]](10-sources.md#s10). Google's own study expects launch below $200 per kg by the mid-2030s [[5]](10-sources.md#s5), which is the learning-curve path here. The build scenarios start at an assumed $1,000 per kg and fall toward the analyst estimate for Starlink [[11]](10-sources.md#s11). Ground costs start at Morgan Stanley's figure [[6]](10-sources.md#s6) and either hold or rise.

## What comes out

Of the 36 combinations, 33 cross over by 2040. The earliest crossing is 2030 and the median is 2033.

Launch price does most of the work. If the contract price holds through 2031 and ground costs stay flat, a design-mass satellite built slowly never catches up by 2040. If launch follows SpaceX's stated goal, almost every other combination crosses in the early 2030s.

## How to read the chart

Both lines show the cost of everything except chips, per kW of compute, per year of service. The orbit line spreads a satellite and its launch over a seven-year life. The ground line spreads a building over 14 years and adds running costs. Where the orbit line dips under the ground line, a satellite ordered that year beats a data center ordered that year.
