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

import os
import re
import string
import warnings
from typing import Dict, Set
import unicodedata

from goose3.utils import FileHelper, deprecated
from goose3.utils.constants import CAMEL_CASE_DEPRICATION
from goose3.utils.encoding import DjangoUnicodeDecodeError, smart_str, smart_unicode

SPACE_SYMBOLS = re.compile(r"[\s\xa0\t]")
TABSSPACE = re.compile(r"[\s\t]+")


META_OPEN = re.compile(r"<meta", re.I)
META_CHARSET = re.compile(r'charset=[\s"\']*([a-zA-Z0-9_-]+)', re.I)
XML_ENCODING = re.compile(r'^<\?xml.*?encoding=["\']*([a-zA-Z0-9\-_]+?) *?["\'>]')


def get_encodings_from_content(content):
    """Return encodings from given content string: the charset of each <meta> tag, then any xml declaration.
    Based on: https://github.com/sigmavirus24/requests-toolbelt/blob/master/requests_toolbelt/utils/deprecated.py
    :param content: string to extract encodings from."""
    if isinstance(content, bytes):
        content = content.decode("utf-8", errors="ignore")

    # walk the <meta ...> tags once and only look for the charset inside each tag; a single regex spanning
    # `<meta.*?charset=` rescans the rest of the line for every <meta and is quadratic on hostile pages
    charsets = []
    pos = 0
    while True:
        match = META_OPEN.search(content, pos)
        if match is None:
            break
        end = content.find(">", match.start())
        tag = content[match.start() :] if end == -1 else content[match.start() : end + 1]
        charset = META_CHARSET.search(tag)
        if charset:
            charsets.append(charset.group(1))
        if end == -1:
            break
        pos = end + 1

    return charsets + XML_ENCODING.findall(content)


def inner_trim(value):
    if isinstance(value, str):
        # remove tab and white space
        value = re.sub(TABSSPACE, " ", value)
        value = "".join(value.splitlines())
        return value.strip()
    return ""


def encode_value(value):
    string_org = value
    try:
        value = smart_unicode(value)
    except (UnicodeEncodeError, DjangoUnicodeDecodeError):
        value = smart_str(value)
    except Exception:
        value = string_org
    return value


# Aliases
@deprecated(f"Deprecated and to be removed in v{CAMEL_CASE_DEPRICATION}; use inner_trim instead")
def innerTrim(value):
    return inner_trim(value)


@deprecated(f"Deprecated and to be removed in v{CAMEL_CASE_DEPRICATION}; use encode_value instead")
def encodeValue(value):
    return encode_value(value)


class WordStats:
    def __init__(self):
        # total number of stopwords or
        # good words that we can calculate
        self.stop_word_count = 0

        # total number of words on a node
        self.word_count = 0

        # holds an actual list
        # of the stop words we found
        self.stop_words = []

    def get_stop_words(self):
        return self.stop_words

    def set_stop_words(self, words):
        self.stop_words = words

    def get_stopword_count(self):
        return self.stop_word_count

    def set_stopword_count(self, wordcount):
        self.stop_word_count = wordcount

    def get_word_count(self):
        return self.word_count

    def set_word_count(self, cnt):
        self.word_count = cnt


class StopWords:
    _cached_stop_words: Dict[str, Set[str]] = {}

    def __init__(self, language="en"):
        if language not in self._cached_stop_words:
            path = os.path.join("resources", "text", f"stopwords-{language}.txt")
            try:
                content = FileHelper.load_resource_file(path)
                word_list = content.splitlines()
            except OSError:
                word_list = []
            self._cached_stop_words[language] = set(word_list)
        self._stop_words = self._cached_stop_words[language]

    @staticmethod
    def remove_punctuation(content):
        # code taken form
        # http://stackoverflow.com/questions/265960/best-way-to-strip-punctuation-from-a-string-in-python
        if not isinstance(content, str):
            content = content.decode("utf-8")
        tbl = dict.fromkeys(ord(x) for x in string.punctuation)
        return content.translate(tbl)

    @staticmethod
    def candidate_words(stripped_input):
        return re.split(SPACE_SYMBOLS, stripped_input)

    def get_stopword_count(self, content):
        if not content:
            return WordStats()
        stats = WordStats()
        stripped_input = self.remove_punctuation(content)
        candidate_words = self.candidate_words(stripped_input)
        overlapping_stopwords = []
        i = 0
        for word in candidate_words:
            i += 1
            if word.lower() in self._stop_words:
                overlapping_stopwords.append(word.lower())

        stats.set_word_count(i)
        stats.set_stopword_count(len(overlapping_stopwords))
        stats.set_stop_words(overlapping_stopwords)
        return stats


class StopWordsChinese(StopWords):
    """Chinese segmentation"""

    def __init__(self, language="zh"):
        # force zh languahe code
        super().__init__(language="zh")

    @staticmethod
    def candidate_words(stripped_input):
        # jieba build a tree that takes sometime
        # avoid building the tree if we don't use
        # chinese language
        try:
            import jieba  # type: ignore
        except ImportError:
            warnings.warn("jieba is not installed. To use Chinese, one must install the jieba package")
            return []
        return jieba.cut(stripped_input, cut_all=True)


class StopWordsArabic(StopWords):
    """Arabic segmentation"""

    def __init__(self, language="ar"):
        # force ar languahe code
        super().__init__(language="ar")

    @staticmethod
    def remove_punctuation(content):
        return content

    @staticmethod
    def candidate_words(stripped_input):
        try:
            import nltk  # type: ignore
        except ImportError:
            warnings.warn("NLTK is not installed. To use Arabic, one must install the nltk package")
            return []
        stemmer = nltk.stem.isri.ISRIStemmer()
        words = []
        for word in nltk.tokenize.wordpunct_tokenize(stripped_input):
            words.append(stemmer.stem(word))
        return words


class StopWordsKorean(StopWords):
    """Korean segmentation"""

    def __init__(self, language="ko"):
        super().__init__(language="ko")
        # Korean StopWords are attached at noun without a space
        # To find the stopwords in given sentences quickly, Ahocorasick is needed
        import ahocorasick  # type: ignore

        self.auto = ahocorasick.Automaton()
        for word in self._stop_words:
            self.auto.add_word(word, word)
        self.auto.make_automaton()

    def get_stopword_count(self, content):
        if not content:
            return WordStats()
        stats = WordStats()
        stripped_input = self.remove_punctuation(content)
        candidate_words = self.candidate_words(stripped_input)
        overlapping_stopwords = []
        for item in self.auto.iter("".join(candidate_words)):
            overlapping_stopwords.append(item[1])

        stats.set_word_count(len(candidate_words))
        stats.set_stopword_count(len(overlapping_stopwords))
        stats.set_stop_words(overlapping_stopwords)
        return stats


class StopWordsJapanese(StopWords):
    """Japanese segmentation"""

    _tagger = None

    def __init__(self, language="ja"):
        super().__init__(language)

    @classmethod
    def candidate_words(cls, stripped_input):
        if cls._tagger is None:
            try:
                from fugashi import Tagger

                cls._tagger = Tagger()
            except ImportError:
                warnings.warn(
                    "fugashi is not installed. To use Japanese, one must install the fugashi[unidic-lite] package"
                )
                return []

        s = unicodedata.normalize("NFKC", stripped_input)
        return [el.surface for el in cls._tagger(s)]
