# Copyright 2026 Overte contributors.
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the Android host JDK search path."""
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from host_jdk import prepare_host_jdk


class HostJdkTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.path = self.root / 'bin'
        self.path.mkdir()
        env = patch.dict(os.environ, {'PATH': str(self.path)}, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def make_jdk(self, name):
        home = self.root / name
        (home / 'bin').mkdir(parents=True)
        for tool in ('java', 'javac'):
            (home / 'bin' / tool).touch(mode=0o755)
        return home

    def test_missing_alternatives_use_one_complete_jdk(self):
        jdk = self.make_jdk('temurin-21-jdk-amd64')
        for tool in ('java', 'javac'):
            (self.path / tool).symlink_to(self.root / 'missing' / tool)
        prepare_host_jdk(self.root)
        self.assertEqual(os.environ['JAVA_HOME'], str(jdk))
        for tool in ('java', 'javac'):
            self.assertEqual(shutil.which(tool), str(jdk / 'bin' / tool))

    def test_explicit_jdk_precedes_system_fallback(self):
        self.make_jdk('temurin-21-jdk-amd64')
        chosen = self.make_jdk('prepared')
        os.environ['JAVA_HOME'] = str(chosen)
        prepare_host_jdk(self.root)
        self.assertEqual(shutil.which('javac'), str(chosen / 'bin/javac'))

    def test_working_path_is_preserved(self):
        self.make_jdk('temurin-21-jdk-amd64')
        os.environ['PATH'] = str(self.make_jdk('prepared') / 'bin')
        before = dict(os.environ)
        prepare_host_jdk(self.root)
        self.assertEqual(dict(os.environ), before)

    def test_incomplete_jdk_does_not_mask_missing_tools(self):
        jdk = self.make_jdk('temurin-21-jdk-amd64')
        (jdk / 'bin/javac').unlink()
        prepare_host_jdk(self.root)
        self.assertEqual(os.environ['PATH'], str(self.path))
        self.assertNotIn('JAVA_HOME', os.environ)


if __name__ == '__main__':
    unittest.main()
