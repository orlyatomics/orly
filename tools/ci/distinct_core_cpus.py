#!/usr/bin/env python3
"""Print N CPUs this process may run on, each on a different physical core.

orlyi's default 4-CPU layout puts its two fast runners on CPU positions 1 and 3. Whether those
are two physical cores or two hyper-threads of one depends on how the host numbers its siblings:
(0,1),(2,3) gives two cores, (0,2),(1,3) gives one. On one core, two compute-bound reads barely
run faster than one, so a check that two fast runners read in parallel fails on some runners and
passes on others. This picks CPUs from the highest down, one per sibling group, and prints them
comma-separated for --fast_cores. Where the topology can't be read, each CPU counts as its own
core.
"""

import argparse
import os
import sys


def siblings(cpu, sys_cpu_dir):
    path = os.path.join(sys_cpu_dir, f"cpu{cpu}", "topology", "thread_siblings_list")
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return str(cpu)


def pick(cpus, count, sys_cpu_dir):
    seen, picked = set(), []
    for cpu in sorted(cpus, reverse=True):
        group = siblings(cpu, sys_cpu_dir)
        if group in seen:
            continue
        seen.add(group)
        picked.append(cpu)
        if len(picked) == count:
            break
    return sorted(picked)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("count", type=int)
    parser.add_argument("--sys-cpu-dir", default="/sys/devices/system/cpu")
    args = parser.parse_args()
    cpus = sorted(os.sched_getaffinity(0))
    for cpu in cpus:
        print(f"cpu{cpu} siblings {siblings(cpu, args.sys_cpu_dir)}", file=sys.stderr)
    picked = pick(cpus, args.count, args.sys_cpu_dir)
    if len(picked) < args.count:
        print(f"only {len(picked)} physical core(s) available, wanted {args.count}", file=sys.stderr)
        return 1
    print(",".join(map(str, picked)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
