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

from goose3 import Goose

from .test_base import TestExtractionBase


class TestMetas(TestExtractionBase):
    def test_meta_encoding(self):
        # test that the encoding is pulled from the metadata, and also
        # show that we are pulling the cleaned text even though the encoding
        # doesn't match!
        article = self.getArticle()
        self.assertEqual(article.meta_encoding, self.data["meta_encoding"])

        # NOTE: The encoding doesn't match what we actually need!
        try:
            article.cleaned_text.encode(article.meta_encoding[0])
            self.assertFalse(True)
        except:
            self.assertTrue(True)


class TestCanonicalLink(unittest.TestCase):
    def canonical(self, href, url="http://example.com:8080/dir/article.html"):
        html = f'<html><head><link rel="canonical" href="{href}"></head><body><p>text</p></body></html>'
        with Goose() as g:
            return g.extract(raw_html=html, url=url).canonical_link

    def test_relative_canonical(self):
        self.assertEqual(self.canonical("other.html"), "http://example.com:8080/dir/other.html")
        self.assertEqual(self.canonical("/other.html"), "http://example.com:8080/other.html")
        self.assertEqual(self.canonical("../up.html"), "http://example.com:8080/up.html")

    def test_absolute_canonical(self):
        self.assertEqual(self.canonical("https://other.example.org/a"), "https://other.example.org/a")
        self.assertEqual(self.canonical("//cdn.example.org/a"), "//cdn.example.org/a")
