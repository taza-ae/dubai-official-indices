# The official indices: who makes them, how, and why they disagree

Three official series measure Dubai home prices and rents in the open data. Each has its own publisher, base, method
and time span. This file sets out what each publisher says about its index, with the source, and then the reasons two
official price indices can give different answers for the same years.

Nothing here is a Taza index. Every number in `data/` is the publisher's own value; the only change made is the
rebased copy in `data/indices_rebased.csv`, which divides each series by one of its own values.

## At a glance

| | Mo'asher sales price index | Residential Property Price Index | Residential Rent Price Index |
|---|---|---|---|
| Publisher | Dubai Land Department (DLD), made with Property Finder | Dubai Data and Statistics Establishment (DDSE, formerly Dubai Statistics Center), from DLD records | DDSE, from Ejari rent contracts |
| Measures | sale prices of homes | sale prices of homes | rents |
| Frequency in the open data | monthly, quarterly, yearly | quarterly | monthly |
| Base | January 2012 = 1, Q1 2012 = 1, 2012 = 1 | 2024 = 100 | 2024 = 100 |
| Parts | all homes ("villas & units"), flats ("units"), villas | General, Flats, Villas; from Q1 2024 also Primary and Secondary, each Exist and Off-Plan | General, Units, Villas; each New and Renew |
| Span in the open data | March 2011 to May 2024 (monthly) | Q1 2020 to Q3 2026 | January 2025 to November 2026 |
| Method published | yes: hedonic regression, double-imputation Fisher index, smoothed | not found | not found |
| Also published as | an AED "index price" beside each value | | |

"Span in the open data" is what the copies in `sources/` hold. The day each copy was last read from the portal is in
`sources/retrieved.json` and in the `retrieved_date` column of the data.

## 1. Mo'asher, the Dubai Land Department's sales price index

**Who.** The Dubai Land Department, "in cooperation with Property Finder". DLD launched the second edition in June 2020
and published monthly reports and news releases under the Mo'asher name in 2020–2022
([launch release](https://dubailand.gov.ae/en/news-media/dld-partners-with-property-finder-launches-second-edition-of-mo-asher/),
[index page](https://dubailand.gov.ae/en/open-data/residential-properties-price-index-rppi/)).

**Method as published.** DLD's methodology paper, *Dubai House Price Index, Methodology 2020*
([PDF](https://dubailand.gov.ae/media/qnslugbi/the-dubai-house-price-index-methodology.pdf)), says:

- The index is **hedonic**. For each period, the log of the sale price is regressed by ordinary least squares on the
  home's features, from April 2010 on. The features named are property type, size, bedrooms, freehold area, balcony,
  parking, age, registration type (off-plan or secondary), procedure type (full or partial) and location.
- The three indices (all homes, apartments, villas) are **separate models** with slightly different variables. The
  all-homes index is not an average of the other two.
- Prices of a fixed set of homes are imputed for both periods and combined as a **double-imputation Fisher index**
  (the geometric mean of a Laspeyres and a Paasche index).
- **Sales left out:** villas under 112 or over 900 square metres, or under AED 630,000 or over AED 10.3 million;
  apartments under 31 or over 250 square metres, or under AED 250,000 or over AED 6.4 million.
- **Smoothing:** a rolling window of 12 periods for the monthly index, 5 for the quarterly and 2 for the yearly.
- **Base:** January 2012, Q1 2012 and the year 2012, chosen as a calm period.
- **Revisions:** monthly updates do not change earlier releases; errors found later are corrected in every release,
  earlier ones included, and users are told.

**Index price.** Beside each value DLD publishes an AED figure called the index price (for example AED 1,334,010 for
all homes in November 2022). It is in the files as `measure = index_price_aed`. DLD does not define it in the pages we
read; treat it as DLD's own illustration, not as an average sale price.

**Use.** DLD's index page says the index should not be used for commercial purposes such as pricing or investment
decisions, and that no accuracy measures are given. The open copy on the Dubai Data portal is under the portal's Open
Data Licence; DLD's caution is still worth repeating to readers.

**Checked against DLD's own releases.** 32 values from four DLD publications of 2020–2022 were compared with the
portal file (`data/crosscheck_dld_publications.csv`): 31 are equal, one AED index price differs by AED 1. No revision
was seen at those points. One DLD release labels its monthly figures "March 2021"; they are the March 2022 values.

**Where it stops.** The portal file, loaded on 1 November 2026, ends in **May 2024**. Later Mo'asher values, if DLD
still makes them, are not in the open data we hold.

## 2. Residential Property Price Index, Dubai Data and Statistics Establishment

**Who.** The Dubai Data and Statistics Establishment (DDSE), which took over the work of the Dubai Statistics Center. The source file names DDSE and DLD; the records are DLD's registered sales.

**What.** A quarterly index, base **2024 = 100**, for all homes ("General"), flats and villas from Q1 2020. From
Q1 2024 the flats and villas are also split by market and by state:

- **Primary**: a first sale by the developer. **Secondary**: a resale.
- **Exist**: a finished home. **Off-Plan**: a home sold before it is finished.

**Method.** We did not find a published method for this index on the pages we could read without signing in. The
weights, the treatment of mix (size, location, off-plan share) and any smoothing are therefore unknown to us and are
listed in `GAPS.md`. The figures are given here exactly as published.

**Behaviour we can see in the numbers.** Over Q1 2020 to Q1 2024 the General index (+44.2%) sits between Flats
(+34.2%) and Villas (+72.6%), as a weighted average would. It moves about as much from quarter to quarter as the
smoothed Mo'asher: the standard deviation of quarterly changes is 2.6 points against 2.4.

## 3. Residential Rent Price Index, Dubai Data and Statistics Establishment

**Who and what.** DDSE, from **Ejari**, Dubai's register of rent contracts. Monthly, base **2024 = 100**, from
January 2025, for all homes, units (flats) and villas, each split into **New** leases and **Renew** (renewals of an
existing lease).

**Method.** Not found on the pages we could read; see `GAPS.md`.

**What it shows.** Rents on new leases and on renewals did not move together in 2026. New-lease rents for flats peaked
in May 2026 (117.48) and fell to 115.84 by November; renewals rose every month to 115.40. Renewals are limited by
Dubai's rent-increase rules (Decree No. 43 of 2013), so they follow the market late.

**How to read it.** The rent index moves slowly, much like an average of the last twelve months. We rebuilt it from the
open rent contracts. For flat renewals, a twelve-month average stays within about 0.3 points of the published values over
23 months, against 2.7 points without averaging. For new flat leases the figures are 1.0 and 7.3. **This is our inference;
the publisher does not state it where we looked.** In practice the index turns months after rents do: the index for new
flat leases peaked in May 2026, while in a fixed set of apartment buildings the rents on new leases were highest in
February.

## Indices often quoted that are not in this file

- **DLD's Mo'asher rental index.** DLD published a rental Mo'asher in 2022 releases (for example 0.947 for Q1 2022),
  but it is not in the open files we hold. Listed in `GAPS.md`.
- **The DLD/RERA rental index calculator.** This is the tool that sets the legal ceiling for a rent increase. It
  gives an average rent for a given home, not a time series, and it sits behind a captcha.
- **REIDIN, ValuStrat, consultancies.** Private series with their own methods (asking and transaction prices per
  square metre, valuations, averages). The international databases of residential property prices, such as the Bank
  for International Settlements, show REIDIN's series for Dubai and the UAE and label the compiler as private sector.
  They are not official and are not copied here.
- **Taza's own figures.** None are in the data. The reading of the rent index in section 3 rests on a test of ours and says so.

## Why two official price indices disagree

From Q1 2020 to Q1 2024, the only stretch both price indices cover:

| Homes | Mo'asher (DLD) | Residential Property Price Index (DDSE) | Gap, points |
|---|---:|---:|---:|
| All | +45.6% | +44.2% | 1.4 |
| Flats | +49.3% | +34.2% | 15.0 |
| Villas | +65.8% | +72.6% | −6.8 |

Source: `results/overlap_2020q1_2024q1.csv`, computed from the published values.

The city figure agrees. The parts do not. Five reasons, from what the publishers say and what the numbers show:

1. **One method is published, the other is not.** Mo'asher prices a fixed set of home features each period. If the
   DDSE index weights homes differently, or controls less for size and location, then a shift in what sells moves it.
   We cannot say which, because its method was not found.
2. **Mo'asher's all-homes index is its own model.** It is not built from the flats and villas indices, so it can rise
   less than both of them: +45.6% against +49.3% and +65.8%. The DDSE General index behaves like a weighted average
   of its parts. Comparing "all homes" across the two is comparing two different constructions.
3. **Mo'asher leaves out the top end.** Villas above AED 10.3 million and flats above AED 6.4 million are not in it.
   If the dearest homes rose faster than the rest, an index that keeps them would rise more. These files cannot show
   whether that explains the villa gap; neither publisher says so.
4. **Smoothing.** Mo'asher is a rolling average over 12 months (monthly) or 5 quarters (quarterly). It turns later
   than the market, and a quarterly Mo'asher value is not the average of three monthly ones. Compare like with like:
   quarterly with quarterly.
5. **Different base, same change.** 1.666 and 97.52 both describe Q1 2024. Rebasing changes the level only; the
   percentage change between two dates of one series is the same on any base. The rebased file and the chart exist so
   that levels are not compared across bases.

**Revisions.** DLD states that it does not revise past releases except to fix errors, and the 32 points checked
against its 2020–2022 releases match. The two DDSE tables have been read twice so far, on 24 November and
23 December 2026: all 352 values of the first copy were equal in the second (see `SOURCES.md`). `scripts/fetch.py`
reads both tables again and prints every earlier value that the publisher revised; a revised value is recorded in
`CHANGELOG.md`.
