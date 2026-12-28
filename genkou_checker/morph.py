from dataclasses import dataclass
from functools import lru_cache

from sudachipy import dictionary, tokenizer

MAX_CHARS = 5000
MODE = tokenizer.Tokenizer.SplitMode.C


@dataclass(frozen=True)
class Token:
    surface: str
    start: int
    end: int
    pos: tuple
    normalized: str
    reading: str


@lru_cache(maxsize=1)
def _tokenizer():
    return dictionary.Dictionary().create()


def tokenize(text):
    tokens = []
    offset = 0
    for line in text.split("\n"):
        for i in range(0, len(line), MAX_CHARS):
            chunk = line[i:i + MAX_CHARS]
            for m in _tokenizer().tokenize(chunk, MODE):
                tokens.append(_token(m, offset + i))
        offset += len(line) + 1
    return tokens


def _token(m, base):
    pos = tuple(m.part_of_speech()[:2])
    return Token(m.surface(), base + m.begin(), base + m.end(), pos,
                 m.normalized_form(), m.reading_form())