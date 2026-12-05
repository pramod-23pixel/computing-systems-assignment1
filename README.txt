Computing Systems - Individual Assignment - Pramod Shahinath Kasar (2025eb1300077)
Device: Dell 14 Plus (DB14250), Intel Core Ultra 5 226V, Windows 11 Home. All runs were local.

RUN_ALL.cmd                 runs Mission 1, Mission 2 and Mission 3 (run 1) in order (about 5 minutes)
mission1\                   device-profile script + its output
mission2\                   counter logger (opens Edge InPrivate with a temporary profile, 5 tabs) + raw samples + browser-window captures
mission3\threads_benchmark.py   Option 2 artefact: sequential vs threads vs processes, CPU-bound and I/O-bound
mission3\run_followup.cmd       run 2 (shuffled order, wall + CPU time) and run 3 (single-CPU affinity)
report_charts.py            redraws the report figures from the CSV files (needs pandas + matplotlib)
Requirements: Windows, Python 3.10+ (standard library only for the benchmark).
