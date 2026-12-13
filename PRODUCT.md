# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
One person: the owner, analysing their own fixed-rate bond holdings (Italian BTPs, the Austria 2.1% 2117 century bond, similar euro govvies). They open it on a desktop browser at localhost to answer "what happens to this bond's price if yields move by X?".

## Product Purpose
A local price-yield sandbox for a single fixed-coupon bond. Given coupon, frequency, maturity, settlement date and a clean price, it solves the yield and shows how price, duration and convexity behave across a range of yields. Success: the owner can read the yield, the risk numbers and the effect of a yield shock in seconds, and trust them.

## Positioning
Makes convexity visible: it puts the true price curve next to the duration-only (tangent) and duration-plus-convexity estimates, so the gap a yield shock opens between them is something you can see and measure.

## Operating Context
Run with `python app.py` (Flask) and opened at http://localhost:5000. Presets live in `data/bonds.json`. A CLI (`python -m bondcalc analyze`) exists for terminal use.

## Capabilities and Constraints
- Par value is always 100. Prices are entered and shown as % of par.
- The price input is the clean (quoted) price. Accrued interest uses ACT/ACT ICMA from the coupon schedule; dirty = clean + accrued.
- Coupon schedule is generated backwards from maturity. Discounting uses the street (ICMA) convention with a fractional first period.
- Duration, convexity and DV01 are closed-form, computed on the dirty price.
- Single bond at a time; no portfolio, no live market data.

## Evidence on Hand
Presets in `data/bonds.json`: BTP 2.45% 01/09/2033, Austria 2.1% 20/09/2117, a fictional Green-Bond-2035. Preset prices are the owner's own inputs, not live quotes.

## Product Principles
- Numbers first: every chart has a figure you can read off it.
- One yield axis everywhere: all yield charts share range and markers.
- Market conventions over simplifications: clean vs dirty, ACT/ACT, par 100.
- Live: changing an input updates everything, no submit step.
