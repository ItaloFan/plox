from lox_token import Token
from token_type import TokenType

keywords = {
    "and": TokenType.AND,
    "class": TokenType.CLASS,
    "else": TokenType.ELSE,
    "false": TokenType.FALSE,
    "for": TokenType.FOR,
    "fun": TokenType.FUN,
    "if": TokenType.IF,
    "nil": TokenType.NIL,
    "or": TokenType.OR,
    "print": TokenType.PRINT,
    "return": TokenType.RETURN,
    "super": TokenType.SUPER,
    "this": TokenType.THIS,
    "true": TokenType.TRUE,
    "var": TokenType.VAR,
    "while": TokenType.WHILE,
}


# 将输入转为token
class Scanner:
    def __init__(self, src: str):
        self.source: str = src
        self.tokens: list[Token] = []
        self.start: int = 0
        self.current: int = 0
        self.line: int = 0

    def scanTokens(self) -> list[Token]:
        while not self.isAtEnd():
            self.start = self.current
            self.scanToken()
        self.tokens.append(Token(TokenType.EOF, "", None, self.line))
        return self.tokens

    def scanToken(self):
        # 避免循环引用
        from lox import Lox

        char = self.advance()
        match char:
            case "(":
                self.addToken(TokenType.LEFT_PAREN)
            case ")":
                self.addToken(TokenType.RIGHT_PAREN)
            case "{":
                self.addToken(TokenType.LEFT_BRACE)
            case "}":
                self.addToken(TokenType.RIGHT_BRACE)
            case ",":
                self.addToken(TokenType.COMMA)
            case ".":
                self.addToken(TokenType.DOT)
            case "-":
                self.addToken(TokenType.MINUS)
            case "+":
                self.addToken(TokenType.PLUS)
            case ";":
                self.addToken(TokenType.SEMICOLON)
            case "*":
                self.addToken(TokenType.STAR)
            case "!":
                self.addToken(
                    TokenType.BANG_EQUAL if self.match("=") else TokenType.BANG
                )
            case "=":
                self.addToken(
                    TokenType.EQUAL_EQUAL if self.match("=") else TokenType.EQUAL
                )
            case "<":
                self.addToken(
                    TokenType.LESS_EQUAL if self.match("=") else TokenType.LESS
                )
            case ">":
                self.addToken(
                    TokenType.GREATER_EQUAL if self.match("=") else TokenType.GREATER
                )
            case "/":
                if self.match("/"):
                    while self.peek() != "\n" and not self.isAtEnd():
                        self.advance()
                else:
                    self.addToken(TokenType.SLASH)
            # Ignore whitespace.
            case " ":
                pass
            case "\r":
                pass
            case "\t":
                pass
            case "\n":
                self.line += 1
            case '"':
                self.string()
            case _:
                if self.isDigit(char):
                    self.number()
                elif self.isAlpha(char):
                    self.identifier()
                else:
                    Lox.error(self.line, "Unexpected character.")

    def identifier(self):
        while self.isAlphaNumeric(self.peek()):
            self.advance()
        text = self.source[self.start : self.current]
        type = TokenType.IDENTIFIER
        if text in keywords:
            type = keywords[text]
        self.addToken(type)

    def string(self):
        while self.peek() != '"' and not self.isAtEnd():
            if self.peek() == "\n":
                self.line += 1
            self.advance()

        if self.isAtEnd():
            from lox import Lox

            Lox.error(self.line, "Unterminated String.")
            return

        self.advance()
        # 去掉前后双引号
        value = self.source[self.start + 1 : self.current - 1]
        self.addToken(TokenType.STRING, value)

    def number(self):
        while self.isDigit(self.peek()):
            self.advance()
        if self.peek() == "." and self.isDigit(self.peekNext()):
            self.advance()
            while self.isDigit(self.peek()):
                self.advance()
        self.addToken(TokenType.NUMBER, float(self.source[self.start : self.current]))

    # 如果匹配，前进一个字符
    def match(self, expected: str) -> bool:
        if self.isAtEnd():
            return False
        if self.source[self.current] != expected:
            return False

        self.current += 1
        return True

    # 查看下一个字符，但不消耗
    def peek(self):
        if self.isAtEnd():
            return "\0"
        return self.source[self.current]

    def peekNext(self):
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def isAlpha(self, c: str) -> bool:
        """是否为字符"""
        return "a" <= c <= "z" or "A" <= c <= "Z" or c == "_"

    def isAlphaNumeric(self, c: str) -> bool:
        return self.isAlpha(c) or self.isDigit(c)

    def isDigit(self, c: str) -> bool:
        return True if "0" <= c <= "9" else False

    def isAtEnd(self) -> bool:
        return self.current >= len(self.source)

    def addToken(self, tokenType: TokenType, literal: object = None):
        text = self.source[self.start : self.current]
        self.tokens.append(Token(tokenType, text, literal, self.line))

    # 扫描前进一个字符
    def advance(self):
        char = self.source[self.current]
        self.current += 1
        return char
