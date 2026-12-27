import unittest

from goose3 import Goose


class TestMixedContentOrder(unittest.TestCase):
    FIRST = "The first statement is in the article and it should be read before the quotation."
    MIDDLE = "The second statement is in the article and it is the quotation between the paragraphs."
    LAST = "The final statement is in the article and it should be read after the quotation."

    def extract(self, content):
        html = f"<html lang='en'><body><div>{content}</div></body></html>"
        with Goose({"enable_image_fetching": False}) as goose:
            return goose.extract(raw_html=html).cleaned_text

    def assert_text_order(self, content):
        result = self.extract(content)
        self.assertEqual(" ".join(result.replace("• ", "").split()), " ".join((self.FIRST, self.MIDDLE, self.LAST)))

    def test_text_around_block_elements(self):
        for block in (
            f"<p>{self.MIDDLE}</p>",
            f"<blockquote><p>{self.MIDDLE}</p></blockquote>",
            f"<div><p>{self.MIDDLE}</p></div>",
            f"<ul><li>{self.MIDDLE}</li></ul>",
            f"<ol><li>{self.MIDDLE}</li></ol>",
        ):
            with self.subTest(block=block):
                self.assert_text_order(f"{self.FIRST}{block}{self.LAST}")

    def test_photo_credit_does_not_split_surrounding_text(self):
        photo = '<div><img src="/photo.jpg"><span>Photo credit</span></div>'
        result = self.extract(f"{self.FIRST}{photo}{self.LAST}")
        self.assertIn(self.FIRST, result)
        self.assertIn(self.LAST, result)
        self.assertNotIn("\n\n", result)

    def test_photo_with_a_paragraph_keeps_text_order(self):
        for tag in ("p", "span"):
            with self.subTest(tag=tag):
                block = f'<div><img src="/photo.jpg"><{tag}>{self.MIDDLE}</{tag}></div>'
                self.assert_text_order(f"{self.FIRST}{block}{self.LAST}")

    def test_inline_links_stay_with_their_text(self):
        first = self.FIRST.replace("first statement", '<a href="/one">first</a> <a href="/two">statement</a>')
        self.assert_text_order(f"{first}<p>{self.MIDDLE}</p>{self.LAST}")


if __name__ == "__main__":
    unittest.main()
