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

from goose3 import Goose

from .test_base import TestExtractionBase


class TestMetas(TestExtractionBase):
    def test_open_graph_description_fallback(self):
        html = """
        <html><head>
          <meta property="og:description" content="Open Graph description" />
          <meta property="og:keywords" content="one, two" />
        </head><body><article><p>Article body.</p></article></body></html>
        """
        article = Goose({"enable_image_fetching": False}).extract(raw_html=html)

        self.assertEqual(article.meta_description, "Open Graph description")
        self.assertEqual(article.meta_keywords, "one, two")

    def test_standard_metadata_takes_precedence_over_open_graph(self):
        html = """
        <html><head>
          <meta name="description" content="Standard description" />
          <meta name="keywords" content="standard" />
          <meta property="og:description" content="Open Graph description" />
          <meta property="og:keywords" content="open graph" />
        </head><body><article><p>Article body.</p></article></body></html>
        """
        article = Goose({"enable_image_fetching": False}).extract(raw_html=html)

        self.assertEqual(article.meta_description, "Standard description")
        self.assertEqual(article.meta_keywords, "standard")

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
