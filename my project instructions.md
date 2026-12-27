# MP133: DNS Cache Simulator (Simple Guide)

## What is this?
When you visit a website (like `google.com`), your computer looks up its IP address using DNS.
- **Cache Miss (Slow: 50 ms):** Your computer doesn't remember the address, so it asks a DNS server.
- **Cache Hit (Fast: 2 ms):** Your computer remembers the address and uses it immediately.
- **TTL (Time To Live):** How many seconds the computer is allowed to keep the answer before it expires.
- **LRU (Least Recently Used):** If the cache runs out of space, it deletes the website you haven't visited in the longest time.

## Files Included
- `dns_cache_simulator.py` — The Python program (runs all tests and makes the graph).
- `ttl_sweep_results.csv` — Table showing hit rate and lookup time for each TTL.
- `lru_results.csv` — Table showing what happens when the cache size is limited.
- `hit_rate_vs_ttl.png` — Graph of Hit Rate vs. TTL.

## Hand-Checked Test (TTL = 300 s)
- **t = 0 s:** `MISS` (not in cache yet; saved until t = 300 s)
- **t = 200 s:** `HIT` (still valid!)
- **t = 400 s:** `MISS` (expired at 300 s, so it looks up again)
