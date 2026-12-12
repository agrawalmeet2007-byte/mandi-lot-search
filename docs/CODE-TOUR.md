# Follow a buyer's search

Suppose a buyer wants Punjab Basmati, cheapest first. In the local console, the Search button sends a GET request with q, state, sort and limit. The bearer token travels in an Authorization header.

| File or function | What happens |
| --- | --- |
| seed.connect | Opens SQLite and makes columns accessible by name. |
| seed.migrate | Applies numbered SQL files newer than the stored schema version. |
| seed.sample | Uses a row-specific random seed to choose a market and its associated crop, then generates a price, weight, producer group and arrival time. |
| seed.prepare | Takes a writer lock, applies migrations and grows the catalogue to the requested total. A second run at the same target adds no rows. |
| app.serve | Binds a local HTTP listener and creates a private signing key for this session's cursors. |
| Handler.do_GET | Routes requests, checks the bearer token and rejects repeated parameters before opening a database connection. |
| Handler.send, error and send_error | Write the HTTP status and response. Errors share a code and message. log_date_time_string renders local access-log timestamps in IST. |
| search.query | Checks input and chooses one of four supported orderings. It builds parameterised SQL and adds the FTS condition and exact filters. |
| search.page | Retrieves one extra result to decide whether another page exists. It returns up to the requested limit and encodes the last visible row in a cursor. |
| search.token and unpack | Sign the cursor with a server-only secret and verify the signature and search settings on the next request. |
| search.present and indian | Preserve machine-readable fields and add Indian grouping, rupee amounts and IST dates for display. |
| console.search | Sends the HTTP request and shows the response. Next page uses the previous response's cursor. Changing a filter resets it. |
| benchmark.main | Runs each SQL case repeatedly, fetches the rows, prints median, p95 and maximum time, and records its EXPLAIN QUERY PLAN output. |

### Why the page boundary matters

Two lots can both cost ₹3,200.00 per quintal. If page one ends at that price, continuing with only a greater-than price condition skips the other tied lots. The actual comparison uses both price and ID. A cursor also carries the highest ID present at the beginning of the search. New lots receive higher IDs. Existing rows are immutable, so they keep their position.

### Reading the evidence

The state-and-price plan uses the composite state_price index. The text-search plan uses the FTS5 virtual-table index to find IDs and then sorts the matching rows. A search for the word “growers” matches every producer group and exercises this more expensive path. The benchmark measures local warm SQL plus fetching a page. HTTP transport, concurrent clients and cold storage are separate workloads.
