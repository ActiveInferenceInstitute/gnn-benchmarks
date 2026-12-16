# Independent reconstruction

Run `python3.15 -B exploratory/independent.py ..` from the benchmark repository with all twelve sibling repositories present. The checker uses the registered ledger to recompute deletion thresholds, reconstructs interactions from the factorial cell summaries and verifies both shared tables against every domain export. The domain programs independently rerun all grid cells.
