"""Print every skipped test of the suite with its skip reason.

`setup.py test -q` (python/tox.ini's command) reports skips only as a count
("OK (skipped=8)"). This re-runs the SAME suite -- setup.py's
test_suite='google.protobuf.internal', loaded with setuptools' own
ScanningLoader exactly as `setup.py test` does -- and prints one line per skip
reason naming each skipped test, followed by the summary, so the skip report is
the last output of the leg's test run. Run from python/ after the suite, with
the same PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION (python or cpp) it ran under.
"""
import collections
import os
import sys
import unittest

from setuptools.command.test import ScanningLoader

sys.path.insert(0, os.getcwd())
name = (sys.argv[1] if len(sys.argv) > 1 else '') or 'google.protobuf.internal'
suite = ScanningLoader().loadTestsFromName(name)
with open(os.devnull, 'w') as devnull:
  # warnings='default' is what unittest.main (and so `setup.py test`) installs.
  result = unittest.TextTestRunner(
      stream=devnull, verbosity=0, warnings='default').run(suite)

by_reason = collections.defaultdict(list)
for test, reason in result.skipped:
  by_reason[reason].append(test.id())

for test, trace in result.failures + result.errors:
  print('FAILED %s\n%s' % (test.id(), trace))
from google.protobuf.internal import api_implementation
print('==== skipped tests (%s, %s implementation) ===='
      % (name, api_implementation.Type()))
for reason, ids in sorted(by_reason.items()):
  print('SKIPPED x%d [%s]: %s' % (len(ids), reason, ', '.join(sorted(ids))))
print('==== summary: Ran %d tests: %d passed, %d failures, %d errors, %d skipped ===='
      % (result.testsRun,
         result.testsRun - len(result.failures) - len(result.errors)
         - len(result.skipped),
         len(result.failures), len(result.errors), len(result.skipped)))
sys.exit(0 if result.wasSuccessful() else 1)
