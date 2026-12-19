# W2NJR Linked Repeater System - Programming Notes

Source: https://w2njr.net/ (checked 2026-10-24). Re-check the site before relying on
this; repeater details change.

## About

- Started in 1995 as a three-site linked system along the Garden State Parkway; now
  statewide, covering the Atlantic City, New York City and Philadelphia triangle.
- Mostly owned and maintained by K2CB (Eric). W2LI (Tri County Radio Association)
  Murray Hill repeaters are affiliated, linked for nets only.
- Open to all licensed amateurs. No dues, no formal meetings.
- Club license: New Jersey Repeater Association, Manahawkin NJ.
- Priority to mobile operators during drive time; casual users yield to scheduled nets.

## Analog repeaters (all PL 141.3 Hz)

| Location | Output (MHz) | Offset | Call |
|---|---|---|---|
| Manahawkin | 445.075 | -5 | W2NJR |
| Brick Twp | 146.490 | +1 | W2NJR |
| Brick Twp | 448.125 | -5 | W2NJR |
| Toms River | 449.625 | -5 | W2NJR |
| Tinton Falls (NEW) | 449.525 | -5 | W2NJR |
| Wall Twp | 444.350 | +5 | W2NJR |
| Wall Twp | 146.775 | -0.6 | W2NJR |
| Summit | 445.025 | -5 | W2NJR |
| Martinsville | 147.285 | +0.6 | W2NJR |
| Murray Hill | 449.975 | -5 | W2LI (nets) |
| Murray Hill | 147.255 | +0.6 | W2LI (nets) |
| Springfield | 147.345 | +0.6 | W2NJR |
| Springfield | 446.375 | -5 | W2FCC |
| Alpine | 442.900 | +5 | W2NJR |
| Alpine | 146.955 | -0.6 | W2NJR |

Gotchas: Brick 2 m uses a +1 MHz split, and Wall Twp and Alpine UHF use +5 (not -5).
Martinsville (909 ft, 100 W) is the most likely home machine for Kendall Park.

## Linking

- AllStar node 672000 (changed from 616530). AllStar-only testing node 672017.
- EchoLink W2NJR-R, node 21005.

## DMR (CC1, TS1, TG 313333)

W2NJR-owned: Union 449.475, Springfield 446.325, Watchung 449.425 (all -5 MHz).
Affiliated: Bridgewater 448.175 (W2SOM), Springfield 146.685 (W2FCC, -0.6),
Howell 440.300 (KB2RF, +5), Toms River 447.51875 (AC2DW, CC2), Manahawkin 445.425 (K2HR, CC3, TS2).

## Scheduled nets

- Morning Friendly Chat Net, daily 10:00 AM
- United County Traffic Net (NJ NTS), nightly 10:00 PM
- NJECT, Thursday 8:30 PM
- NJ/NY YL Net, Wednesday 9:00 PM

## New-site watch (not yet programmable)

- **Egg Harbor Township (Atlantic County):** a Facebook post by John Vitale (seen 2026-12-19)
  says it went live on the W2NJR system as of Fri 2026-12-18, thanks to K2CB Eric. As of
  2026-12-19 it is not on w2njr.net or RepeaterBook, so **frequency, offset and tone are
  unknown**. W2NJR is PL 141.3 everywhere else, but do not assume. This is Egg Harbor Township,
  not Little Egg Harbor (Ocean County). About 60-70 miles from home, so a travel/shore-trip entry.
- **Camden:** an older, undated copy of the W2NJR page showed Camden 445.275, -5, 141.3 as
  "Coming Soon". Unconfirmed; not on the current site.
- w2njr.net says it is still looking for sites in Atlantic, Cape May, Burlington and Camden
  counties, so more additions in South Jersey are likely.
- Re-check w2njr.net and RepeaterBook (search "W2NJR") before each programming session; add a
  row to `codeplugs/W2NJR_analog_CHIRP.csv` only once the frequency is confirmed.

## Stale-entry watch

RepeaterBook still lists a W2NJR West Orange machine on 440.050 (+5, 141.3) that is not on the
current w2njr.net list. If it is in an old radio image, treat it as a delete candidate.
