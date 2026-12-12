# Daily work sheet — 12/12/2026

## Today’s assigned tasks

Build a search API for a farmer-producer organisation with more than a lakh generated records. Support full-text search, filters, sorting and cursor pagination, and provide query timings and a working demo.

## Tasks completed today

- Created the database migrations and generated 1,20,000 produce lots across ten markets.
- Added authenticated search, input validation and a consistent JSON error response.
- Tested pagination with equal sort values and new lots arriving between pages.
- Measured seven query cases and saved the SQLite query plans.
- Prepared the OpenAPI file, short demo, VS Code instructions and project review.

## Work description

I worked on Mandi Lot Search. A buyer can search for Basmati, filter by Punjab, sort by price per quintal and move to the next page. Results show the market, available quantity and arrival time. The prices and producer groups are generated examples.

## Problems faced

Many lots share a price or arrival time. Using either value by itself would leave the starting point for the next page ambiguous.

## How I solved them

I used the lot ID to break ties and saved both values in the cursor. I also saved the highest ID visible on the first page. The pagination test adds new rows and checks the full result order against the original list.

## Learning / key takeaways

A state filter and price sort can use one composite index. A text search takes a different route. SQLite finds the matching words first and may still need to sort those rows. I could see that difference in the query plans and timings.

## Pending tasks

Review the demo on my Windows PC and submit the repository, OpenAPI file and recording in the portal.

## Tomorrow’s plan

Run a filtered search in VS Code, follow its cursor in PowerShell and walk through the query plan before submission.

## Technologies / tools used

Python, SQLite, FTS5, OpenAPI, GitHub Actions, Git, VS Code, Playwright, Canva.

## GitHub / project link

https://github.com/agrawalmeet2007-byte/mandi-lot-search

## Supporting attachments

Use the passing test screenshot, API screenshot or PDF review.
