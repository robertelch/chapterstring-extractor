import re
from .token import Token
from .._enums import TokenType
class Sentence():

    _leading_zeros = re.compile(r'\b0+(\d+(\.\d+)?)\b')
    _space_around_punct = re.compile(r'(?<!\d)([:;\-\–\—])|([:;\-\–\—])(?!\d)')
    _multi_whitespace = re.compile(r'\s+')
    _remove_parens_word_or_digit = re.compile(r'\(([A-Za-z]+|\d+)\)')
    _space_before_numbers = re.compile(r'(?<![\d\s\(\-:])(?<!\d\.)(\d+(?:\.\d+)?)')

    def __init__(self, text: str):
        self.sentence = text
        self.tokens = self._preprocess(self.sentence)
        gin_lambda = lambda type_: [t for t in self.tokens if t.type == type_]
        self.gin = {
            TokenType.CHAPTER: gin_lambda(TokenType.CHAPTER),
            TokenType.VOLUME: gin_lambda(TokenType.VOLUME),
            TokenType.NUMBER: gin_lambda(TokenType.NUMBER),
            TokenType.TEXT: gin_lambda(TokenType.TEXT),
        }


    def _preprocess(self, text: str):
        text = text.lower()
        text = text.strip()
        text = Sentence._space_around_punct.sub(r' \1\2', text)
        text = Sentence._multi_whitespace.sub(' ', text)
        text = Sentence._remove_parens_word_or_digit.sub('', text)
        text = Sentence._space_before_numbers.sub(r' \1', text)
        text = Sentence._leading_zeros.sub(r'\1', text)

        unfinished_tokens = [Token(tok, i) for i, tok in enumerate(text.split())]
        tokens = [Token.empty(), *unfinished_tokens, Token.empty()]

        for prev, curr, nxt in zip(tokens, tokens[1:], tokens[2:]):
            curr.previous_token = prev
            curr.next_token = nxt

        return tokens

    def __repr__(self):
        return f"Sentence(tokens={self.tokens})"