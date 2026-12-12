# Produce lot catalogue

An FPO buyer searches lots by crop, variety or market, narrows the result by state or crop, and compares asking prices per quintal. Each generated record describes a lot, its quantity in kg and its arrival time. The catalogue is append-only. Every price and producer name is illustrative.

Use integer paise for prices and UTC epoch seconds for arrival times. Keep machine fields in JSON alongside Indian display strings. An external-content SQLite FTS5 table indexes names and places. Composite B-tree indexes support price and arrival ordering. Migrations run before the deterministic seed in a single write transaction.

For tied prices or timestamps, order by the unique lot ID in the same direction. The first page captures the maximum ID. Following pages seek past the previous pair and ignore higher IDs. A signed cursor binds this snapshot to the filters and sort. Empty results have an empty list and no cursor.
