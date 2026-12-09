import os
from pathlib import Path
import shutil
import unittest
import uuid

import distinct_core_cpus as dcc


class DistinctCoreCpusTest(unittest.TestCase):
    def topology(self, groups):
        root = Path.cwd() / ".ci-checks" / f"cpu-fixture-{uuid.uuid4().hex}"
        root.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, root)
        for group in groups:
            text = ",".join(map(str, group))
            for cpu in group:
                d = root / f"cpu{cpu}" / "topology"
                d.mkdir(parents=True)
                (d / "thread_siblings_list").write_text(text + "\n")
        return str(root)

    def test_adjacent_siblings_keep_the_default_fast_cpus(self):
        root = self.topology([(0, 1), (2, 3)])
        self.assertEqual(dcc.pick(range(4), 2, root), [1, 3])

    def test_interleaved_siblings_avoid_one_core(self):
        # The default {1, 3} would be one physical core here.
        root = self.topology([(0, 2), (1, 3)])
        self.assertEqual(dcc.pick(range(4), 2, root), [2, 3])

    def test_no_topology_counts_each_cpu_as_a_core(self):
        root = self.topology([])
        self.assertEqual(dcc.pick(range(4), 2, root), [2, 3])

    def test_too_few_cores(self):
        root = self.topology([(0, 1)])
        self.assertEqual(dcc.pick(range(2), 2, root), [1])


if __name__ == "__main__":
    unittest.main()
