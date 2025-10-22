import re
from .._enums import TokenType
from functools import cached_property

class Token():

    token_strings = {
        TokenType.CHAPTER: ["ch", "c" , "chapter", "chapters", "chap", "chp",   "cha", "episode", "ep"],
        TokenType.VOLUME: ["vol", "volume", "v", "vo", "tome", "volu", "volum"]
    }

    NON_ALPHANUMERIC_PATTERN = re.compile(r'[^A-Za-z0-9 ]+')
    NUMERIC_PATTERN = re.compile(r'\d')

    is_of_type = lambda text, token_list: Token.NON_ALPHANUMERIC_PATTERN.sub('', text) in token_list
    is_numeric = lambda text: bool(Token.NUMERIC_PATTERN.findall(text))


    def __init__(self, token: str, position: int):
        text = token.strip()
        
        self.position = position

        self.next_token: Token = None
        self.previous_token: Token = None

        def get_token_type():
            if Token.is_numeric(text): return TokenType.NUMBER
            elif Token.is_of_type(text, Token.token_strings[TokenType.CHAPTER]): return TokenType.CHAPTER
            elif Token.is_of_type(text, Token.token_strings[TokenType.VOLUME]): return TokenType.VOLUME
            else: return TokenType.TEXT

        self.type = get_token_type()

        self.content = token

    def __repr__(self): return repr({"type": str(self.type._name_), "content": self.content})
    def __hash__(self): return hash(self.content)

    @cached_property
    def priority(self) -> float:
        if not self.type == TokenType.NUMBER:
            raise ValueError("Can't compute priority of non-number token")
        pri = 1
        if "(" in self.content or ")" in self.content: pri -= 2
        if "-" in self.content: pri += 1.5
        if "." in self.content: pri += 1
        if re.search(r'[a-zA-Z]+$', self.content): pri -= 0.5
        if self.content.endswith(("rd","st","nd","th")): pri -= 1
        return pri

    @classmethod
    def empty(cls): return cls("",-1)