from lox_token import Token


class RuntimeError(Exception):
    def __init__(self, token: Token, message: str):
        self.token: Token = token
        self.message = message

    def __str__(self):
        return self.message
