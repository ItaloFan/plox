from lox_callable import LoxCallable
from lox_instance import LoxInstance
from lox_function import LoxFunction


class LoxClass(LoxCallable):
    def __init__(self, name: str, methods: dict[str:LoxFunction]):
        self.name = name
        self.methods = methods

    def findMethod(self, name: str):
        if name in self.methods:
            return self.methods[name]
        return None

    def __str__(self):
        return self.name

    def call(self, interpreter: "Interpreter", arguments: list[object]) -> object:
        instance: LoxInstance = LoxInstance(self)
        initializer: LoxFunction = self.findMethod("init")
        if initializer is not None:
            initializer.bind(instance).call(interpreter, arguments)
        return instance

    def arity(self) -> int:
        initializer: LoxFunction = self.findMethod("init")
        if initializer is None:
            return 0
        return initializer.arity()
