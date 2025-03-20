from token_type import TokenType


class Token:
    type: TokenType
    lexeme: str
    literal: object
    line: int

    def __init__(self, type: TokenType, lexeme: str, literal: object, line: int):
        self.type = type
        self.lexeme = lexeme
        self.literal = literal
        self.line = line

    def __str__(self) -> str:
        return (
            self.type.name
            + " "
            + self.lexeme
            + " "
            + (self.literal if self.literal else "")
        )

    def __repr__(self):
        return self.__str__()
