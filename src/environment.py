from __future__ import annotations
from lox_token import Token
from runtime_error import RuntimeError


class Environment:
    def __init__(self, enclosing: Environment = None):
        """
        enclosing: 最近的外部block
        """
        self.enclosing: Environment = enclosing
        self.values: dict[str, object] = {}

    def get(self, name: Token) -> object:
        if name.lexeme in self.values:
            return self.values[name.lexeme]
        if self.enclosing is not None:
            return self.enclosing.get(name)
        raise RuntimeError(name, "Undefined variable '" + name.lexeme + "'.")

    def define(self, name: str, value: object):
        self.values[name] = value

    def ancestor(self, distance: int):
        environment: Environment = self
        for i in range(distance):
            environment = environment.enclosing
        return environment

    def getAt(self, distance: int, name: str):
        return self.ancestor(distance).values.get(name)

    def assignAt(self, distance: int, name: Token, value: object):
        self.ancestor(distance).values[name.lexeme] = value

    def assign(self, name: Token, value: object):
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return

        raise RuntimeError(name, "Undefined variable '" + name.lexeme + "'.")
