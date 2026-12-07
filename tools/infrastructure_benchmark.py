"""Bounded, general-purpose Linux machine diagnostics (no physical simulation)."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import tempfile
from statistics import median
from time import perf_counter

MIB = 1024**2


def read_text(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def cgroup_limits():
    root = Path("/sys/fs/cgroup")
    lines = (read_text("/proc/self/cgroup") or "").splitlines()
    relative = next((line[3:] for line in lines if line.startswith("0::")), None)
    if relative is None or not (root / "cgroup.controllers").exists():
        return {"version": "unknown_or_v1", "limits": []}
    leaf = root / relative.lstrip("/")
    if not leaf.is_dir():
        return {"version": "v2", "limits": [], "note": "process cgroup not visible"}
    limits = []
    for path in (leaf, *leaf.parents):
        if path != root and root not in path.parents:
            break
        entry = {"path": str(path.relative_to(root))}
        for name in ("cpu.max", "memory.max", "memory.current", "cpuset.cpus.effective"):
            entry[name] = read_text(path / name)
        limits.append(entry)
    quotas = []
    headrooms = []
    caps = []
    for item in limits:
        cpu = (item["cpu.max"] or "").split()
        if len(cpu) == 2 and cpu[0].isdigit() and cpu[1].isdigit() and int(cpu[1]) > 0:
            quotas.append(int(cpu[0])/int(cpu[1]))
        cap, current = item["memory.max"], item["memory.current"]
        if cap and cap.isdigit():
            caps.append(int(cap))
            if current and current.isdigit():
                headrooms.append(max(0, int(cap)-int(current)))
    return {"version": "v2", "limits": limits,
            "visible_cpu_quota": min(quotas, default=None),
            "visible_memory_limit_bytes": min(caps, default=None),
            "visible_memory_headroom_bytes": min(headrooms, default=None)}


def cpu_ticks():
    line = (read_text("/proc/stat") or "").splitlines()
    if not line or not line[0].startswith("cpu "):
        return None
    values = [int(x) for x in line[0].split()[1:]]
    return (sum(values[:8]), values[7]) if len(values) >= 8 else None


def steal_fraction(before, after):
    if before is None or after is None or after[0] <= before[0]:
        return None
    return (after[1]-before[1])/(after[0]-before[0])


def available_memory():
    for line in (read_text("/proc/meminfo") or "").splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1])*1024
    return None


def inventory():
    affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else []
    return {"platform": platform.platform(), "python": platform.python_version(),
            "logical_cpus": os.cpu_count(), "affinity": affinity,
            "available_memory_bytes": available_memory(), "cgroup": cgroup_limits()}


def integer_task(task):
    seed, steps = task
    x = seed
    for _ in range(steps):
        x = (1664525*x + 1013904223) & 0xffffffff
    return x


def worker_counts(cap):
    return [n for n in (1, 2, 4, 8) if n <= cap]


def cpu_benchmark(counts, steps, repeats):
    tasks = [(i+1, steps) for i in range(16)]
    output = []
    reference = None
    for workers in counts:
        times = []
        matches = True
        steals = []
        for _ in range(repeats):
            before = cpu_ticks()
            start = perf_counter()
            if workers == 1:
                result = list(map(integer_task, tasks))
            else:
                with ProcessPoolExecutor(max_workers=workers) as pool:
                    result = list(pool.map(integer_task, tasks))
            times.append(perf_counter()-start)
            steals.append(steal_fraction(before, cpu_ticks()))
            if reference is None:
                reference = result
            matches = matches and result == reference
        output.append({"workers": workers, "seconds": times,
                       "median_seconds": median(times), "checksum_matches": matches,
                       "cpu_steal_fractions": steals})
    baseline = output[0]["median_seconds"]
    for row in output:
        row["speedup"] = baseline/row["median_seconds"]
    return output


def memory_benchmark(size_mib, repeats):
    import numpy as np
    output = []
    for dtype in (np.float32, np.float64):
        n = size_mib*MIB // np.dtype(dtype).itemsize
        a = np.ones(n, dtype=dtype)
        b = np.ones_like(a)
        c = np.empty_like(a)
        np.add(a, b, out=c)
        times = []
        for _ in range(repeats):
            start = perf_counter()
            np.add(a, b, out=c)
            times.append(perf_counter()-start)
        elapsed = median(times)
        output.append({"dtype": np.dtype(dtype).name, "array_bytes": a.nbytes,
                       "working_set_bytes": 3*a.nbytes, "seconds": times,
                       "median_seconds": elapsed,
                       "effective_gib_per_second": 3*a.nbytes/elapsed/1024**3,
                       "million_elements_per_second": n/elapsed/1e6,
                       "checksum_matches": bool(np.all(c == 2))})
        del a, b, c
    return output


def blas_child(size, repeats):
    import numpy as np
    a = np.ones((size, size), dtype=np.float64)
    b = np.ones_like(a)
    c = np.empty_like(a)
    np.matmul(a, b, out=c)
    times = []
    for _ in range(repeats):
        start = perf_counter()
        np.matmul(a, b, out=c)
        times.append(perf_counter()-start)
    actual = None
    try:
        from threadpoolctl import threadpool_info
        actual = [{"internal_api": p.get("internal_api"), "num_threads": p.get("num_threads")}
                  for p in threadpool_info() if p.get("user_api") == "blas"]
    except ImportError:
        pass
    return {"seconds": times, "median_seconds": median(times), "matrix_size": size,
            "observed_blas_pools": actual, "checksum_matches": bool(np.all(c == size)),
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def blas_benchmark(counts, size, repeats):
    output = []
    for threads in counts:
        env = os.environ.copy()
        for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                    "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
            env[key] = str(threads)
        proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--blas-child",
                               str(size), str(repeats)], env=env, text=True,
                              capture_output=True, check=True, timeout=90)
        row = json.loads(proc.stdout)
        row["requested_threads"] = threads
        output.append(row)
    baseline = output[0]["median_seconds"]
    for row in output:
        row["speedup"] = baseline/row["median_seconds"]
    return output


def write_json(path, report):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(report, indent=2, allow_nan=False)+"\n"
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
            handle.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def run(profile, max_workers):
    if sys.platform != "linux":
        raise ValueError("This diagnostic requires Linux")
    info = inventory()
    cap = min(max_workers, len(info["affinity"]) or info["logical_cpus"] or 1)
    quota = info["cgroup"].get("visible_cpu_quota")
    if quota is not None:
        cap = min(cap, max(1, int(quota)))
    counts = worker_counts(cap)
    # Keep numerical allocations small even on the full profile.
    steps, size_mib, matrix, repeats = (
        (50000, 8, 384, 2) if profile == "quick" else (1000000, 64, 1024, 3))
    headrooms = [v for v in (info["available_memory_bytes"],
                 info["cgroup"].get("visible_memory_headroom_bytes")) if v is not None]
    if headrooms and min(headrooms) < 1024*MIB:
        raise ValueError("Less than 1 GiB visible memory headroom; skipping benchmarks")
    start = perf_counter()
    cpu = cpu_benchmark(counts, steps, repeats)
    memory = memory_benchmark(size_mib, repeats)
    blas = blas_benchmark(counts, matrix, repeats)
    import numpy as np
    return {"schema_version": 1, "scope": "Generic machine diagnostics only",
            "profile": profile, "inventory": info, "numpy_version": np.__version__,
            "settings": {"requested_max_workers": max_workers, "worker_counts": counts,
                         "integer_steps_per_task": steps, "integer_tasks": 16,
                         "array_size_mib": size_mib, "matrix_size": matrix, "repeats": repeats},
            "cpu": cpu, "memory": memory, "blas": blas,
            "peak_rss_kib": {"parent": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                             "largest_reaped_child": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss},
            "elapsed_seconds": perf_counter()-start,
            "passed": all(row["checksum_matches"] for row in cpu+memory+blas)}


def write_html(path, report):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    fig = make_subplots(rows=1, cols=3, subplot_titles=("Integer workload",
                         "Array addition", "BLAS matrix multiply"))
    for data, x, y, col, name in (
        (report["cpu"], "workers", "speedup", 1, "CPU speedup"),
        (report["memory"], "dtype", "effective_gib_per_second", 2, "Effective GiB/s"),
        (report["blas"], "requested_threads", "speedup", 3, "BLAS speedup"),
    ):
        fig.add_trace(go.Bar(x=[str(r[x]) for r in data], y=[r[y] for r in data],
                             name=name), row=1, col=col)
        fig.update_yaxes(title_text=name, row=1, col=col)
    fig.update_layout(title="Generic infrastructure diagnostics", showlegend=False)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(path), include_plotlyjs=True)


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--blas-child":
        size, repeats = map(int, sys.argv[2:])
        if not 1 <= size <= 1024 or not 1 <= repeats <= 3:
            raise SystemExit("invalid child benchmark settings")
        print(json.dumps(blas_child(size, repeats), allow_nan=False))
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("quick", "full"), default="quick")
    parser.add_argument("--max-workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--output", type=Path, default=Path("results/infrastructure-benchmark.json"))
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    if args.html and args.html.resolve() == args.output.resolve():
        parser.error("JSON and HTML paths must differ")
    try:
        report = run(args.profile, args.max_workers)
    except ValueError as exc:
        parser.error(str(exc))
    write_json(args.output, report)
    if args.html:
        write_html(args.html, report)
    print(f"{'PASS' if report['passed'] else 'FAIL'}: {args.output}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
