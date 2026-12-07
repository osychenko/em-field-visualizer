# Phase 14A — Generic Linux infrastructure diagnostics

A standalone, bounded benchmark for an Ubuntu VM or Linux workstation.
It does not invoke or change the scientific experiments or dashboard.

```bash
python tools/infrastructure_benchmark.py --profile quick --max-workers 4
python tools/infrastructure_benchmark.py --profile full --max-workers 8 --output results/infrastructure-benchmark.json --html results/infrastructure-benchmark.html
python -m unittest discover -s tests -p test_infrastructure_benchmark.py -v
```

No new required dependencies, root access, system changes, or large temporary
datasets. NumPy and Plotly are existing dependencies; threadpoolctl is optional
for verifying BLAS thread counts. The full profile uses three 64 MiB arrays
sequentially for each dtype (plus a temporary boolean verification array);
the matrix benchmark uses three 1024-square float64 arrays. Python runtime,
BLAS workspace and child processes add overhead. The tool refuses to start
when visible memory headroom is below 1 GiB. This is a preliminary safeguard,
not a hard memory cap. Avoid concurrent heavy workloads.

## Interpretation

- CPU: fixed generic integer arithmetic with exact checksum comparison,
  medians across repetitions, process startup included, and guest-wide
  CPU steal fraction during each measurement.
- Memory: NumPy array addition, effective bytes moved (two reads and one
  write) divided by time. Not a direct measurement of DRAM bandwidth; caches
  and write allocation can affect it. Float32 and Float64 use equal bytes.
- BLAS: matrix multiplication with requested thread counts in isolated
  subprocesses; warm-up excluded from timing. Actual pool size is reported
  only when optional threadpoolctl is available.
- Limits: process affinity and visible cgroup v2 ancestry. Host-side quotas
  may be hidden; v1 is not resolved.
- RSS: parent peak and largest reaped child peak, not total simultaneous
  memory consumption. Units are KiB on Linux.
- PASS means workload checksums matched; no speedup threshold is enforced.

This is a short general-purpose diagnostic, not a sustained thermal stress
test or a prediction of application performance. No disk throughput benchmark
is included; filesystem writes are limited to reports. The full profile may
still be too short to detect contention that occurs over minutes.
