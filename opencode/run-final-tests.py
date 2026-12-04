#!/usr/bin/env python3
import unittest
loader = unittest.TestLoader()
suite = loader.discover("/mnt/d/submission.zip/NEXUS/nexu-builder/tests")
runner = unittest.TextTestRunner(verbosity=2)
res = runner.run(suite)
print("FAILURES:", [t.id() for t, _ in res.failures])
print("ERRORS:", [t.id() for t, _ in res.errors])
print("SKIPPED:", [t.id() for t, _ in res.skipped])
