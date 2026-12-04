#!/usr/bin/env python3
import subprocess, sys
sys.path.insert(0, "/mnt/d/submission.zip/NEXUS/nexu-builder/tests")
import test_build_setup_ps1 as t
import unittest

suite = unittest.TestSuite()
suite.addTest(t.PowerShellHarnessTests("test_harness_reports_no_failures"))
r = unittest.TextTestRunner(verbosity=2).run(suite)
print("RESULT:", r)
