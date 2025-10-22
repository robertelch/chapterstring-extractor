import json
import re
from functools import reduce
from typing import Optional
from ._enums import TokenType
from ._classes import Token, Sentence
from ._const import NOT_WANTED
from ._conversion_config import ConversionConfig    


def _additional_chapter_check(sentence: Sentence, afflicted_tokens: set[Token], chapter, volume):
    number_tokens = sentence.gin[TokenType.NUMBER]
    cnumber_tokens = len(number_tokens)
    if not chapter and not volume and cnumber_tokens == 1:
        chapter = number_tokens[0]
        afflicted_tokens.add(chapter)

    def compare_priority(t1: Token, t2: Token):
        priority1 = t1.priority
        priority2 = t2.priority
        if t1.position > t2.position:
            priority1 += .5
        else:
            priority1 -= .5
        if priority1 > priority2:
            return t1
        else:
            return t2


    if not chapter and cnumber_tokens > 0:
        numbers = [i for i in number_tokens if i not in afflicted_tokens]
        chapter = reduce(compare_priority, numbers)
        afflicted_tokens.add(chapter)

    return chapter

def _initial_chapter_or_volume(token_type: TokenType, sentence: Sentence, afflicted_tokens: set[Token]):
    token_list = sentence.gin[token_type]

    if not token_list: return None
    if len(token_list) == 1: likely = token_list[0]
    else: likely = sorted(token_list, key=lambda x: Token.token_strings[token_type].index(x.content))[0]

    next_tok = likely.next_token
    prev_tok = likely.previous_token

    if prev_tok.content == "bonus":
        afflicted_tokens.update([next_tok, prev_tok, likely])

    if prev_tok.content != "bonus":
        afflicted_tokens.update([next_tok, likely])

        if next_tok.type == TokenType.NUMBER:
            return next_tok
    return None

def _replace_series_titles(conv_str: str, titles: list[str]) -> str:
    pattern = "|".join(map(re.escape, titles))
    return re.sub(pattern, "", conv_str, flags=re.IGNORECASE)

def extract(config: ConversionConfig, oconv_str: str, *, titles: Optional[list[str]] = None):
    afflicted_tokens: set[Token] = set()

    chapter = NOT_WANTED
    volume = NOT_WANTED
    title = NOT_WANTED

    if config.use_series_titles:
        conv_str = _replace_series_titles(oconv_str, titles)
    else:
        conv_str = oconv_str

    sentence = Sentence(conv_str)

    if config.extract_volumes:
        volume = _initial_chapter_or_volume(TokenType.VOLUME, sentence=sentence, afflicted_tokens=afflicted_tokens)

    if config.extract_serials:
        chapter = _initial_chapter_or_volume(TokenType.CHAPTER, sentence=sentence, afflicted_tokens=afflicted_tokens)
        chapter = _additional_chapter_check(sentence=sentence, afflicted_tokens=afflicted_tokens, chapter=chapter, volume=volume)

    if config.extract_titles:
        if not chapter:
            title = oconv_str

        _title = conv_str
        pattern = "|".join(map(re.escape, [t.content for t in afflicted_tokens]))

        _title = re.sub(pattern, '', _title, flags=re.IGNORECASE)

        _title = re.sub(r'\s+', ' ', _title).strip()
        title = _title.strip(" -:—–")

    return {
        "chapter": chapter,
        "volume": volume,
        "title": title
    }

def batch_extract(config: ConversionConfig, oconv_strs: list[str], *, titles: Optional[list[str]] = None):
    """chapters, volumes, titles"""
    res = [extract(config, g, titles=titles) for g in oconv_strs]
    chapters = [a["chapter"] for a in res]
    volumes = [a["volume"] for a in res]
    _titles = [a["title"] for a in res]
    return (chapters, volumes, _titles)