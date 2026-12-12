# Agriculture search API submission

## Completion note

The search API covers 1,20,000 generated produce lots across ten Indian markets. It supports full-text search, state and crop filters, four sort options and stable cursor pagination. The tests check that adding new lots between pages does not change the original result list. Seven benchmark cases met the 100 ms p95 target on the recorded local run. Prices display in rupees, quantities use Indian digit grouping and arrival times use IST.

## Required links

- [Repository](https://github.com/agrawalmeet2007-byte/mandi-lot-search)
- [API reference](API.md) and [OpenAPI file](openapi.json)
- [Download the screen recording](https://github.com/agrawalmeet2007-byte/mandi-lot-search/releases/download/demo-v1/mandi-demo.mp4)
- [Download the API screenshot](https://github.com/agrawalmeet2007-byte/mandi-lot-search/releases/download/demo-v1/api-proof.png)
- [Tests](tests.txt), [query plans](query-plans.txt) and [project review](project-review.pdf)

## Retrospective

The clearest test was adding new rows after fetching page one and then comparing the complete traversal with the original list of IDs. That caught exactly the kind of missing or repeated lot a buyer would notice. Generating records from market-specific crop and variety combinations also made the demo easier to follow.

For a deployment trial, I would repeat the benchmark with multiple readers and a cold cache on the intended server. I would also ask the FPO which local crop names and spellings its buyers actually search for.
