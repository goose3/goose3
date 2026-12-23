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

from .test_base import TestExtractionBase, linked_data_html


class TestSchema(TestExtractionBase):
    def test_schema_list(self):
        # test that the encoding is pulled from the metadata, and also
        # show that we are pulling the cleaned text even though the encoding
        # doesn't match!
        article = self.getArticle()
        self.assertEqual(article.schema, self.data["schema"])

    def test_schema_graph(self):
        article = self.getArticle()
        self.assertEqual(article.schema, self.data["schema"])


NEWS_ARTICLE = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": "Headline"}


class TestSchemaShapes(unittest.TestCase):
    def extract_schema(self, *objects):
        with Goose() as g:
            return g.extract(raw_html=linked_data_html(*objects)).schema

    def test_non_dict_entries_are_skipped(self):
        self.assertEqual(self.extract_schema([1, "text", None, NEWS_ARTICLE]), NEWS_ARTICLE)
        self.assertEqual(self.extract_schema({"@context": "https://schema.org", "@graph": [1, "text"]}), None)
        self.assertEqual(self.extract_schema("text", 1, NEWS_ARTICLE), NEWS_ARTICLE)

    def test_graph_inside_array(self):
        article = {"@type": "NewsArticle", "headline": "First"}
        graph = {"@context": "https://schema.org", "@graph": [article]}
        self.assertEqual(self.extract_schema(graph), article)
        self.assertEqual(self.extract_schema([graph]), article)
        self.assertEqual(self.extract_schema([graph, NEWS_ARTICLE]), article)

    def test_array_graph_with_unrelated_context_is_skipped(self):
        graph = {"@context": "https://example.com", "@graph": [{"@type": "NewsArticle"}]}
        self.assertEqual(self.extract_schema([graph, NEWS_ARTICLE]), NEWS_ARTICLE)

    def test_context_variants(self):
        for context in ("https://schema.org/", "http://schema.org/", ["https://schema.org", {"@language": "en"}]):
            with self.subTest(context=context):
                article = dict(NEWS_ARTICLE, **{"@context": context})
                self.assertEqual(self.extract_schema(article), article)

    def test_other_context_ignored(self):
        self.assertIsNone(self.extract_schema(dict(NEWS_ARTICLE, **{"@context": "https://example.com"})))

    def test_type_list(self):
        article = dict(NEWS_ARTICLE, **{"@type": ["WebPage", "NewsArticle"]})
        self.assertEqual(self.extract_schema(article), article)
        self.assertIsNone(self.extract_schema(dict(NEWS_ARTICLE, **{"@type": ["WebPage", "Person"]})))
