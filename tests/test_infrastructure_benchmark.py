import json
from pathlib import Path
import tempfile
import unittest

from tools.infrastructure_benchmark import (
    cpu_benchmark, integer_task, memory_benchmark, steal_fraction,
    worker_counts, write_json,
)


class InfrastructureTests(unittest.TestCase):
    def test_worker_counts(self):
        self.assertEqual(worker_counts(7), [1, 2, 4])
        self.assertEqual(worker_counts(8), [1, 2, 4, 8])

    def test_integer_deterministic(self):
        self.assertEqual(integer_task((1, 1)), 1015568748)
        rows = cpu_benchmark([1, 2], 100, 1)
        self.assertTrue(all(r["checksum_matches"] for r in rows))
        self.assertEqual(rows[0]["speedup"], 1.0)

    def test_memory(self):
        rows = memory_benchmark(1, 2)
        self.assertEqual([r["dtype"] for r in rows], ["float32", "float64"])
        self.assertTrue(all(r["checksum_matches"] for r in rows))
        self.assertTrue(all(r["effective_gib_per_second"] > 0 for r in rows))

    def test_steal(self):
        self.assertAlmostEqual(steal_fraction((100, 5), (200, 15)), 0.1)
        self.assertIsNone(steal_fraction(None, (200, 15)))
        self.assertIsNone(steal_fraction((200, 15), (200, 15)))

    def test_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"nested"/"out.json"
            write_json(path, {"passed": True})
            self.assertEqual(json.loads(path.read_text()), {"passed": True})
            with self.assertRaises(ValueError):
                write_json(path, {"invalid": float("nan")})
            self.assertEqual(json.loads(path.read_text()), {"passed": True})


if __name__ == "__main__":
    unittest.main()
