"""
This is a python port of "Goose" orignialy licensed to Gravity.com
under one or more contributor license agreements.  See the NOTICE file
distributed with this work for additional information
regarding copyright ownership.

Python port was written by Xavier Grangier for Recrutae

Gravity.com licenses this file
to you under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance
with the License.  You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

import unittest
import warnings

from goose3.utils import deprecated
from goose3.version import version_info

from .test_base import fail_after


class TestDeprecationHelpers(unittest.TestCase):
    """keep the deprecation tooling working between deprecation cycles"""

    def test_deprecated_warns_once(self):
        @deprecated("use new_name instead")
        def old_name(value):
            return value * 2

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.assertEqual(old_name(2), 4)
            self.assertEqual(old_name(3), 6)
        self.assertEqual(len(caught), 1)
        self.assertIs(caught[0].category, DeprecationWarning)
        self.assertIn("old_name is now deprecated! use new_name instead", str(caught[0].message))
        self.assertEqual(old_name.__name__, "old_name")

    def test_fail_after_before_removal_version(self):
        next_major = f"{version_info[0] + 1}.0.0"
        self.assertEqual(fail_after(next_major)(lambda: "ran")(), "ran")

    def test_fail_after_at_removal_version(self):
        current = ".".join(str(x) for x in version_info)
        with self.assertRaisesRegex(AssertionError, "old_name is depricated and must be removed by version"):
            fail_after(current, "old_name")(lambda: "ran")()
