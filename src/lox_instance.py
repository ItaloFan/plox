# from lox_class import LoxClass
from lox_token import Token
from runtime_error import RuntimeError
from lox_function import LoxFunction


class LoxInstance:
    def __init__(self, klass: "LoxClass"):
        self.klass: "LoxClass" = klass
        self.fields: dict[str:object] = {}

    def get(self, name: Token):
        if name.lexeme in self.fields:
            return self.fields[name.lexeme]
        method: LoxFunction = self.klass.findMethod(name.lexeme)
        if method is not None:
            return method.bind(self)
        raise RuntimeError(name, f"Undefined property '{name.lexeme}'. ")

    def set(self, name: Token, value: object):
        self.fields[name.lexeme] = value

    def __str__(self):
        return f"{self.klass.name} instance. "
