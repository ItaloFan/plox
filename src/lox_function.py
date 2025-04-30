# from interpreter import Interpreter
from lox_callable import LoxCallable
from stmt import Function
from environment import Environment
from lox_return import LoxReturn


class LoxFunction(LoxCallable):
    def __init__(
        self, declaration: Function, closure: Environment, isInitializer: bool = False
    ):
        self.declaration: Function = declaration
        self.closure: Environment = closure
        self.isInitializer = isInitializer

    def bind(self, instance: "LoxInstance"):
        environment: Environment = Environment(self.closure)
        environment.define("this", instance)
        return LoxFunction(self.declaration, environment, self.isInitializer)

    def call(self, interpreter: "Interpreter", arguments: list[object]):
        environment: Environment = Environment(self.closure)
        for i in range(len(arguments)):
            environment.define(self.declaration.params[i].lexeme, arguments[i])
        try:
            interpreter.executeBlock(self.declaration.body, environment)
        except LoxReturn as lox_return:
            return lox_return.value
        if self.isInitializer:
            return self.closure.getAt(0, "this")
        return None

    def arity(self) -> int:
        return len(self.declaration.params)

    def __str__(self):
        return f"<fn {self.declaration.name.lexeme}>"
