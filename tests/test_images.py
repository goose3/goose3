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

import io
import os
import shutil
import tempfile
import unittest

import requests
import requests_mock
from PIL import Image as PILImage

from goose3 import Goose
from goose3.configuration import Configuration
from goose3.image import Image, ImageDetails
from goose3.network import NetworkError
from goose3.utils.images import ImageUtils

from .test_base import ARTICLE_PARAGRAPH, TestExtractionBase, linked_data_html

CURRENT_PATH = os.path.dirname(os.path.abspath(__file__))


class ImageExtractionTests(TestExtractionBase):
    def getConfig(self):
        config = Configuration()
        config.enable_image_fetching = True
        return config

    def assert_top_image(self, fields, expected_value, result_image):
        # test if the result value
        # is an Goose Image instance
        msg = "Result value is not a Goose Image instance"
        self.assertTrue(isinstance(result_image, Image), msg=msg)

        # expected image
        expected_image = Image()
        for k, v in list(expected_value.items()):
            setattr(expected_image, f"_{k}", v)
        msg = "Expected value is not a Goose Image instance"
        self.assertTrue(isinstance(expected_image, Image), msg=msg)

        # check
        msg = "Returned Image is not the one expected"
        self.assertIn(result_image.src, expected_image.src, msg=msg)

        fields = vars(expected_image)
        for k, v in list(fields.items()):
            msg = "Returned Image attribute '%s' is not the one expected" % k
            self.assertEqual(getattr(expected_image, k), getattr(result_image, k), msg=msg)

    def test_basic_image(self):
        article = self.getArticle()
        fields = ["top_image"]
        self.runArticleAssertions(article=article, fields=fields)

    def test_base64_image(self):
        article = self.getArticle()
        fields = ["top_image"]
        self.runArticleAssertions(article=article, fields=fields)

    def _test_known_image_css(self, article):
        # check if we have an image in article.top_node
        images = self.parser.get_elements_by_tag(article.top_node, tag="img")
        self.assertEqual(len(images), 0)

        # we dont' have an image in article.top_node
        # check if the correct image was retrieved
        # using the known-image-css.txt
        fields = ["cleaned_text", "top_image"]
        self.runArticleAssertions(article=article, fields=fields)

    def test_known_image_name_parent(self):
        article = self.getArticle()
        self._test_known_image_css(article)

    def test_known_image_css_parent_class(self):
        article = self.getArticle()
        self._test_known_image_css(article)

    def test_known_image_css_parent_id(self):
        article = self.getArticle()
        self._test_known_image_css(article)

    def test_known_image_css_class(self):
        article = self.getArticle()
        self._test_known_image_css(article)

    def test_known_image_css_id(self):
        article = self.getArticle()
        self._test_known_image_css(article)

    def test_known_image_empty_src(self):
        "Tests that img tags for known image sources with empty src attributes are skipped."
        article = self.getArticle()
        self._test_known_image_css(article)

    def test_opengraph_tag(self):
        article = self.getArticle()
        self._test_known_image_css(article)

    def test_reportagenewsarticle(self):
        article = self.getArticle()
        self._test_known_image_css(article)


class ImageUtilsTests(unittest.TestCase):
    def setUp(self):
        self.path = f"{CURRENT_PATH}/data/images/50850547cc7310bc53e30e802c6318f1"
        self.expected_results = {"width": 476, "height": 317, "mime_type": "JPEG"}

    def test_utils_get_image_dimensions(self):
        image_detail = ImageUtils.get_image_dimensions(self.path)

        # test if we have an ImageDetails instance
        self.assertTrue(isinstance(image_detail, ImageDetails))

        # test image_detail attribute
        for k, v in list(self.expected_results.items()):
            self.assertEqual(getattr(image_detail, k), v)

    def test_detail(self):
        image_detail = ImageUtils.get_image_dimensions(self.path)

        # test if we have an ImageDetails instance
        self.assertTrue(isinstance(image_detail, ImageDetails))

        # test image_detail attribute
        for k, v in list(self.expected_results.items()):
            self.assertEqual(getattr(image_detail, k), v)

        # test image_detail get_ methode
        for k, v in list(self.expected_results.items()):
            attr = "get_%s" % k
            self.assertEqual(getattr(image_detail, attr)(), v)

        # test image_detail set_ methode
        expected_results = {"width": 10, "height": 10, "mime_type": "PNG"}

        for k, v in list(expected_results.items()):
            attr = "set_%s" % k
            getattr(image_detail, attr)(v)

        for k, v in list(expected_results.items()):
            attr = "get_%s" % k
            self.assertEqual(getattr(image_detail, attr)(), v)


def png_bytes(width, height, padding=0):
    """A real PNG of the given size, padded so it passes the minimum byte size check"""
    buf = io.BytesIO()
    PILImage.new("RGB", (width, height)).save(buf, "PNG")
    return buf.getvalue() + b"\0" * padding


class ImageFetchingBase(unittest.TestCase):
    """Image extraction against mocked image responses"""

    url = "http://example.com/article.html"

    def setUp(self):
        self.storage = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.storage, ignore_errors=True)

    def extract(self, html, responses, **config):
        config = dict({"enable_image_fetching": True, "local_storage_path": self.storage}, **config)
        with requests_mock.Mocker() as mock, Goose(config) as g:
            for url, kwargs in responses.items():
                mock.get(url, **kwargs)
            return g.extract(raw_html=html, url=self.url)


class SchemaImageShapesTests(ImageFetchingBase):
    big_png = {"content": png_bytes(600, 400, padding=9000)}

    def test_opengraph_image_list(self):
        metas = "".join(
            f'<meta property="og:image" content="http://example.com/{name}.png">' for name in ("first", "second")
        )
        html = f"<html><head>{metas}</head><body><div>{ARTICLE_PARAGRAPH}</div></body></html>"
        article = self.extract(html, {requests_mock.ANY: self.big_png})
        self.assertEqual(article.top_image.src, "http://example.com/first.png")
        self.assertEqual(article.top_image.extraction_type, "opengraph")

    def test_schema_image_shapes(self):
        first = "http://example.com/first.png"
        for image in (first, [first, "http://example.com/second.png"], {"url": first}, [{"url": first}]):
            with self.subTest(image=image):
                html = linked_data_html({"@context": "https://schema.org", "@type": "NewsArticle", "image": image})
                article = self.extract(html, {requests_mock.ANY: self.big_png})
                self.assertEqual(article.top_image.src, first)
                self.assertEqual(article.top_image.extraction_type, "schema.org")


class ImageCandidateTests(ImageFetchingBase):
    def test_image_after_small_image_is_considered(self):
        # the small image is rejected on byte size; the image right after it must still be a candidate
        imgs = "".join(f'<img src="http://example.com/{name}.png">' for name in ("small", "big1", "big2"))
        html = f"<html><body><div>{ARTICLE_PARAGRAPH}{imgs}{ARTICLE_PARAGRAPH}</div></body></html>"
        responses = {
            "http://example.com/small.png": {"content": png_bytes(10, 10)},
            "http://example.com/big1.png": {"content": png_bytes(600, 400, padding=9000)},
            "http://example.com/big2.png": {"content": png_bytes(600, 400, padding=9000)},
        }
        article = self.extract(html, responses)
        self.assertEqual(article.top_image.src, "http://example.com/big1.png")

    def test_known_image_names_not_accumulated(self):
        from goose3.extractors import images

        before = list(images.KNOWN_IMG_DOM_NAMES)
        html = f"<html><body><div>{ARTICLE_PARAGRAPH}</div></body></html>"
        self.url = "http://cnn.com/article.html"  # cnn.com has custom image classes in known-image-css.txt
        for _ in range(3):
            self.extract(html, {})
        self.assertEqual(images.KNOWN_IMG_DOM_NAMES, before)


class FailedImageTests(ImageFetchingBase):
    def page(self, *srcs):
        imgs = "".join(f'<img src="{src}">' for src in srcs)
        return f"<html><body><div>{ARTICLE_PARAGRAPH}{imgs}{ARTICLE_PARAGRAPH}</div></body></html>"

    def test_not_strict_skips_failed_downloads(self):
        good = "http://example.com/good.png"
        responses = {
            "http://example.com/timeout.png": {"exc": requests.exceptions.ConnectTimeout},
            "http://example.com/refused.png": {"exc": requests.exceptions.ConnectionError},
            good: {"content": png_bytes(600, 400, padding=9000)},
        }
        html = self.page("http://example.com/timeout.png", "http://example.com/refused.png", good)
        article = self.extract(html, responses, strict=False)
        self.assertEqual(article.top_image.src, good)
        self.assertTrue(article.cleaned_text)

    def test_not_strict_skips_broken_data_uri(self):
        good = "http://example.com/good.png"
        html = self.page("data:image/png;base64,not*base64", good)
        article = self.extract(html, {good: {"content": png_bytes(600, 400, padding=9000)}}, strict=False)
        self.assertEqual(article.top_image.src, good)

    def test_strict_raises_on_failed_download(self):
        html = self.page("http://example.com/missing.png")
        with self.assertRaises(NetworkError):
            self.extract(html, {"http://example.com/missing.png": {"status_code": 404}}, strict=True)
        with self.assertRaises(requests.exceptions.ConnectionError):
            self.extract(html, {"http://example.com/missing.png": {"exc": requests.exceptions.ConnectionError}})
