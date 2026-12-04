#!/usr/bin/env python3
import unittest
loader = unittest.TestLoader()
suite = loader.discover("/mnt/d/submission.zip/NEXUS/nexu-builder/tests")
runner = unittest.TextTestRunner(verbosity=1)
res = runner.run(suite)
print("FAILURES:")
for t, _ in res.failures:
    print("  ", t.id())
print("ERRORS:")
for t, _ in res.errors:
    print("  ", t.id())
print("SKIPPED:")
for t, _ in res.skipped:
    print("  ", t.id())
