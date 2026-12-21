import unittest

from goose3 import Goose


class TestArticleLists(unittest.TestCase):
    INTRO = "This is a short article about how to prepare a pie in the kitchen."
    END = "The pie should be baked in the oven for an hour before it is ready."

    def extract(self, content, **config):
        html = f"<html lang='en'><body><article><p>{self.INTRO}</p>{content}<p>{self.END}</p></article></body></html>"
        with Goose({"enable_image_fetching": False, **config}) as goose:
            return goose.extract(raw_html=html).cleaned_text

    def test_short_ingredients(self):
        ingredients = "<ul><li>Flour</li><li></li><li>Brown sugar</li></ul>"
        self.assertEqual(self.extract(ingredients), f"{self.INTRO}\n• Flour\n• Brown sugar\n\n{self.END}")
        self.assertEqual(
            self.extract(ingredients, pretty_lists=False), f"{self.INTRO}\nFlour\nBrown sugar\n\n{self.END}"
        )
        self.assertEqual(self.extract(ingredients, parse_lists=False), f"{self.INTRO}\n\n{self.END}")

    def test_short_step_between_long_steps(self):
        first = "Stir the sugar in the butter until it is smooth."
        last = "Brush the pastry with the egg and bake in the oven."
        steps = f"<ol><li>{first}</li><li>Chill.</li><li>{last}</li></ol>"
        self.assertEqual(self.extract(steps), f"{self.INTRO}\n• {first}\n• Chill.\n• {last}\n\n{self.END}")

    def test_navigation_and_short_paragraphs_still_filtered(self):
        links = '<ul><li><a href="/">Home</a></li><li><a href="/faq">FAQ</a></li></ul>'
        menu = '<ul role="menu"><li>Back</li><li>Next</li></ul>'
        self.assertEqual(self.extract(links + menu + "<p>Share</p>"), f"{self.INTRO}\n\n{self.END}")

    def test_explicit_list_roles(self):
        items = '<ul role="list"><li role="listitem">Salt</li><li role="listitem">Pepper</li></ul>'
        self.assertEqual(self.extract(items), f"{self.INTRO}\n• Salt\n• Pepper\n\n{self.END}")

    def test_hidden_and_interactive_labels_still_filtered(self):
        for items in (
            "<ul>Next</ul>",
            "<ul hidden><li>Home</li></ul>",
            '<ul aria-hidden="true"><li>Home</li></ul>',
            '<ul><li role="link">Home</li></ul>',
            "<ul><li hidden>Home</li></ul>",
            "<ul><li>...</li></ul>",
        ):
            with self.subTest(items=items):
                self.assertEqual(self.extract(items), f"{self.INTRO}\n\n{self.END}")

    def test_parenthesized_caption_still_filtered(self):
        step = "Stir the sugar in the butter until it is smooth."
        steps = f"<ol><li>{step}</li><li>(This is a photo of the author of the story.)</li></ol>"
        self.assertEqual(self.extract(steps), f"{self.INTRO}\n• {step}\n\n{self.END}")
