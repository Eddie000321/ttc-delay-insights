# Findings – TTC Delay Analysis

Every number here comes from the cleaned CSV and can be printed again with
`python analysis/findings.py`.

## Coverage

| Mode | Period | Records | Records per year |
| --- | --- | --- | --- |
| Bus | January 2014 – July 2025, without 2021 | 699,705 | 57,784 |
| Streetcar | January 2014 – July 2025 | 155,844 | 13,578 |
| Subway | January 2018 – July 2025 | 155,130 | 20,675 |

"Records per year" averages 2018–2020 and 2022–2024, the years for which all
three modes have a complete file.

## Delay Length

- Bus delays are the longest: the median is 10 minutes, against 8 for streetcars.
- 61% of subway records list a delay of zero minutes, so the subway median is 0.
- Means are less reliable (bus 20.3, streetcar 14.0, subway 2.9 minutes): 2,065 bus records list a delay of more than 12 hours.
- The gap to the previous vehicle follows the same order: median 20 minutes for buses, 15 for streetcars, 0 for the subway.

## Time of Day

- 7–9 AM has 1.15 to 1.27 times as many records as an average hour, and 4–6 PM has 1.25 to 1.43 times as many.
- The busiest single hour differs by mode: 3 PM for buses, 6 AM for streetcars and 10 PM for the subway.

## Causes

- Buses and streetcars: mechanical problems are the largest group, with 34% and 30% of all records.
- Subway: disorderly patrons (`SUDP`) and injured or ill customers in stations (`MUIS`) lead with about 10% each. Causes that name a signal make up 4%.
- Subway records with a weather, snow or storm cause peak in January and February (648 of 857).

## Stations

- The subway stations with the most records are Finch, Kennedy, Kipling, Bloor and Vaughan Metropolitan Centre. All but Bloor are the end of a line.

## Limitations

- Bus and streetcar files give a cause in words until 2024 and as a code from 2025, so cause totals do not connect across that change.
- `Code Descriptions.csv` explains the codes. The same code can mean different things on different modes.
- Some vehicle IDs are missing or inconsistent across files.
