from token_type import TokenType


class Token:

    def __init__(self, type: TokenType, lexeme: str, literal: object, line: int):
        """
        lexeme: 语素，对应字符串
        literal: 实际对象
        """
        self.type: TokenType = type
        self.lexeme: str = lexeme
        self.literal: object = literal
        self.line: int = line

    def __str__(self) -> str:
        return (
            self.type.name
            + " "
            + self.lexeme
            + ((" " + str(self.literal)) if self.literal else "")
        )

    def __repr__(self):
        return self.__str__()
