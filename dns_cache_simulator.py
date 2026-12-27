"""
DNS Cache Simulator (Simplified Edition)
FEE 3131 Module 6: Network Protocols

What this script does:
1. Runs the hand-checked test (TTL = 300 s at t = 0, 200, 400 s).
2. Generates a repeatable log of 500 DNS queries over ~1 hour.
3. Tests how different TTL values affect hit rate and lookup time.
4. Tests how a cache size limit (LRU removal) affects hit rate.
5. Saves results to CSV files and plots Hit Rate vs. TTL.
"""

import csv
import random
from collections import OrderedDict
import matplotlib.pyplot as plt


def simulate_dns_cache(query_log, ttl_map, default_ttl=300, hit_time=2.0, miss_time=50.0, capacity=None):
    """Simulate a DNS cache with TTL expiry and optional LRU size limit."""
    cache = OrderedDict()  # stores: domain -> time when it expires
    hits = 0
    misses = 0
    evictions = 0
    events = []

    total_time_cached = 0.0
    total_time_uncached = len(query_log) * miss_time

    for t, domain in query_log:
        # Step 1: If the entry is expired, delete it
        if domain in cache and t >= cache[domain]:
            del cache[domain]

        # Step 2: Check if the domain is in the cache
        if domain in cache:
            hits += 1
            total_time_cached += hit_time
            cache.move_to_end(domain)  # Mark as most recently used
            events.append((t, domain, "HIT", cache[domain]))
        else:
            misses += 1
            total_time_cached += miss_time
            ttl = ttl_map.get(domain, default_ttl)

            if ttl > 0:
                # If cache is full, remove the least recently used (oldest) item
                if capacity is not None and len(cache) >= capacity:
                    cache.popitem(last=False)
                    evictions += 1
                cache[domain] = t + ttl

            events.append((t, domain, "MISS", t + ttl if ttl > 0 else t))

    hit_rate = (hits / len(query_log) * 100.0) if query_log else 0.0
    return {
        "hits": hits,
        "misses": misses,
        "hit_rate": round(hit_rate, 1),
        "evictions": evictions,
        "time_cached_ms": round(total_time_cached, 1),
        "time_uncached_ms": round(total_time_uncached, 1),
        "time_saved_ms": round(total_time_uncached - total_time_cached, 1),
        "events": events,
    }


def main():
    # --- A. Hand-checked test ---
    print("=== 1. HAND-CHECKED TEST (TTL = 300 s) ===")
    test_log = [(0, "example.com"), (200, "example.com"), (400, "example.com")]
    test_res = simulate_dns_cache(test_log, {"example.com": 300})
    for t, domain, status, exp in test_res["events"]:
        print(f"  t={t:>3}s | {domain} | {status} (expires at {exp}s)")
    print(f"  Result: {test_res['hits']} hit, {test_res['misses']} misses\n")

    # --- B. Seeded query log (500 queries over ~1 hour) ---
    random.seed(42)
    domains = [
        "google.com", "youtube.com", "github.com", "stackoverflow.com",
        "wikipedia.org", "reddit.com", "cloudflare.com", "aws.amazon.com",
        "uonbi.ac.ke", "bbc.com", "openai.com", "pypi.org",
    ]
    weights = [25, 20, 12, 10, 8, 7, 5, 4, 3, 2, 2, 2]

    query_log = []
    t = 0.0
    for _ in range(500):
        t += random.expovariate(1 / 7.2)
        query_log.append((round(t, 1), random.choices(domains, weights=weights, k=1)[0]))

    # --- C. TTL Sweep ---
    ttls = [0, 30, 60, 120, 300, 600, 1200, 1800, 3600]
    hit_rates = []
    print("=== 2. TTL SWEEP (500 queries, hit=2ms, miss=50ms) ===")
    with open("ttl_sweep_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["TTL_s", "Hits", "Misses", "Hit_Rate_pct", "Cached_Time_ms", "Uncached_Time_ms", "Time_Saved_ms"])
        for ttl in ttls:
            r = simulate_dns_cache(query_log, {}, default_ttl=ttl)
            hit_rates.append(r["hit_rate"])
            writer.writerow([ttl, r["hits"], r["misses"], r["hit_rate"], r["time_cached_ms"], r["time_uncached_ms"], r["time_saved_ms"]])
            print(f"  TTL={ttl:>4}s | Hit Rate={r['hit_rate']:5.1f}% | Cached={r['time_cached_ms']:7.1f} ms | Saved={r['time_saved_ms']:7.1f} ms")

    # --- D. Stretch: LRU Cache Size Limit (TTL = 600 s) ---
    print("\n=== 3. LRU CACHE SIZE LIMIT (TTL = 600 s) ===")
    with open("lru_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Capacity", "Hit_Rate_pct", "Evictions", "Cached_Time_ms"])
        for cap in [3, 5, 8, 12]:
            r = simulate_dns_cache(query_log, {}, default_ttl=600, capacity=cap)
            writer.writerow([cap, r["hit_rate"], r["evictions"], r["time_cached_ms"]])
            print(f"  Capacity={cap:>2} | Hit Rate={r['hit_rate']:5.1f}% | Evictions={r['evictions']:>3} | Cached={r['time_cached_ms']:7.1f} ms")

    # --- E. Plot Hit Rate vs. TTL ---
    plt.figure(figsize=(8, 4.8))
    plt.plot(ttls, hit_rates, marker="o", linewidth=2.5, color="#1f77b4")
    plt.title("DNS Cache Hit Rate vs. TTL (500 Queries)", fontsize=13, fontweight="bold")
    plt.xlabel("TTL (seconds)", fontsize=11)
    plt.ylabel("Hit Rate (%)", fontsize=11)
    plt.ylim(0, 105)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.savefig("hit_rate_vs_ttl.png", dpi=150)
    print("\nSaved: ttl_sweep_results.csv, lru_results.csv, hit_rate_vs_ttl.png")


if __name__ == "__main__":
    main()
