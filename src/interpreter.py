from expr import *
from stmt import *
from token_type import TokenType
from runtime_error import RuntimeError
from lox_token import Token
from environment import Environment
import expr, stmt
from lox_callable import LoxCallable
import time
from lox_function import LoxFunction
from lox_return import LoxReturn
from lox_class import LoxClass
from lox_instance import LoxInstance


# 包含expression和statement两类visitor
class Interpreter(expr.Visitor, stmt.Visitor):
    def __init__(self):
        self.global_env: Environment = Environment()
        self.environment = self.global_env
        self.locals: dict[int, int] = {}

        # native function
        class Clock(LoxCallable):
            def arity(self) -> int:
                return 0

            def call(self, interpreter: Interpreter, arguments: list[object]):
                return time.time()

            def __str__(self):
                return "<native fn>"

        self.global_env.define("clock", Clock())

    def interpret(self, statements: list[Stmt]):
        try:
            for stmt in statements:
                self.execute(stmt)
        except RuntimeError as e:
            from lox import Lox

            Lox.runtimeError(e)

    @staticmethod
    def visitLiteralExpr(expr: Literal):
        return expr.value

    def visitLogicalExpr(self, expr: Logical):
        left: object = self.evaluate(expr.left)
        if expr.operator.type == TokenType.OR:
            if self.isTruthy(left):
                return left
        else:
            if not self.isTruthy(left):
                return left
        return self.evaluate(expr.right)

    def visitSetExpr(self, expr: Set):
        _object: object = self.evaluate(expr._object)
        if not isinstance(_object, LoxInstance):
            raise RuntimeError(expr.name, "Only instances have fields.")
        value: object = self.evaluate(expr.value)
        _object.set(expr.name, value)
        return value

    def visitSuperExpr(self, expr: Super):
        distance: int = self.locals[id(expr)]
        superclass: LoxClass = self.environment.getAt(distance, "super")
        obj: LoxInstance = self.environment.getAt(distance - 1, "this")
        method: LoxFunction = superclass.findMethod(expr.method.lexeme)
        if method is None:
            raise RuntimeError(
                expr.method, f"Undefined propserty '{expr.method.lexeme}'."
            )
        return method.bind(obj)

    def visitThisExpr(self, expr: This):
        return self.lookUpVariable(expr.keyword, expr)

    def visitGroupingExpr(self, expr: Grouping):
        return self.evaluate(expr.expression)

    def visitUnaryExpr(self, expr: Unary):
        right = self.evaluate(expr.right)
        match expr.operator.type:
            case TokenType.MINUS:
                self.checkNumberOperand(expr.operator, right)
                return -float(right)
            case TokenType.BANG:
                return not self.isTruthy(right)
        return None

    def visitVariableExpr(self, expr: Variable):
        return self.lookUpVariable(expr.name, expr)

    def lookUpVariable(self, name: Token, expr: Expr):
        if id(expr) in self.locals:
            distance: int = self.locals[id(expr)]
            return self.environment.getAt(distance, name.lexeme)
        else:
            return self.global_env.get(name)

    @staticmethod
    def checkNumberOperand(operator: Token, operand: object):
        if isinstance(operand, float):
            return
        raise RuntimeError(operator, "Operand must be a number.")

    @staticmethod
    def checkNumberOperands(operator: Token, left: object, right: object):
        if isinstance(left, float) and isinstance(right, float):
            return
        raise RuntimeError(operator, "Operand must be numbers.")

    def visitBinaryExpr(self, expr: Binary):
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)
        match expr.operator.type:
            case TokenType.MINUS:
                self.checkNumberOperands(expr.operator, left, right)
                return float(left) - float(right)
            case TokenType.PLUS:
                if isinstance(left, float) and isinstance(right, float):
                    return float(left) + float(right)
                elif isinstance(left, str) and isinstance(right, str):
                    return str(left) + str(right)
                raise RuntimeError(
                    expr.operator, "Operands must be two numbers or two strings."
                )
            case TokenType.SLASH:
                self.checkNumberOperands(expr.operator, left, right)
                if right == 0:
                    raise RuntimeError(expr.operator, "Number division by zero. ")
                return float(left) / float(right)
            case TokenType.STAR:
                self.checkNumberOperands(expr.operator, left, right)
                return float(left) * float(right)
            case TokenType.GREATER:
                self.checkNumberOperands(expr.operator, left, right)
                return float(left) > float(right)
            case TokenType.GREATER_EQUAL:
                self.checkNumberOperands(expr.operator, left, right)
                return float(left) >= float(right)
            case TokenType.LESS:
                self.checkNumberOperands(expr.operator, left, right)
                return float(left) < float(right)
            case TokenType.LESS_EQUAL:
                self.checkNumberOperands(expr.operator, left, right)
                return float(left) <= float(right)
            case TokenType.EQUAL_EQUAL:
                return left == right
            case TokenType.BANG_EQUAL:
                return left != right
        return None

    def visitCallExpr(self, expr: Call) -> object:
        callee: object = self.evaluate(expr.callee)
        arguments = []
        for argument in expr.arguments:
            arguments.append(self.evaluate(argument))
        if not isinstance(callee, LoxCallable):
            raise RuntimeError(expr.paren, "Can only call functions and classes.")
        func: LoxCallable = callee
        if not len(arguments) == func.arity():
            raise RuntimeError(
                expr.paren,
                f"Expected {func.arity()} arguments but got {len(arguments)}.",
            )
        return func.call(self, arguments)

    def visitGetExpr(self, expr: Get):
        _object: object = self.evaluate(expr._object)
        if isinstance(_object, LoxInstance):
            return _object.get(expr.name)
        raise RuntimeError(expr.name, "Only instances have properties.")

    # 除了None和False，其余全部为True
    @staticmethod
    def isTruthy(obj: object) -> bool:
        if obj is None:
            return False
        if isinstance(obj, bool):
            return bool(obj)
        return True

    @staticmethod
    def stringfy(val: object) -> str:
        if val is None:
            return "nil"
        if isinstance(val, float) and str(val).endswith(".0"):
            return str(val)[:-2]
        if isinstance(val, bool):
            return "true" if val else "false"

        return str(val)

    def evaluate(self, expr: Expr):
        return expr.accept(self)

    def execute(self, stmt: Stmt):
        stmt.accept(self)

    def resolve(self, expr: Expr, depth: int):
        self.locals[id(expr)] = depth

    def executeBlock(self, statements: list[Stmt], environment: Environment):
        previous: Environment = self.environment
        try:
            self.environment = environment
            for stmt in statements:
                self.execute(stmt)
        finally:
            self.environment = previous

    def visitIfStmt(self, stmt: If):
        if self.isTruthy(self.evaluate(stmt.condition)):
            self.execute(stmt.thenBranch)
        elif stmt.elseBranch is not None:
            self.execute(stmt.elseBranch)

    def visitBlockStmt(self, stmt: Block) -> None:
        self.executeBlock(stmt.statements, Environment(self.environment))

    def visitClassStmt(self, stmt: Class):
        superclass: object = None
        if stmt.superclass is not None:
            superclass = self.evaluate(stmt.superclass)
            if not isinstance(superclass, LoxClass):
                raise RuntimeError(stmt.superclass.name, "Superclass must be a class.")
        self.environment.define(stmt.name.lexeme, None)

        if stmt.superclass is not None:
            self.environment = Environment(self.environment)
            self.environment.define("super", superclass)

        methods: dict[str:LoxFunction] = {}
        for method in stmt.methods:
            function: LoxFunction = LoxFunction(
                method, self.environment, method.name.lexeme == "init"
            )
            methods[method.name.lexeme] = function
        klass: LoxClass = LoxClass(stmt.name.lexeme, superclass, methods)

        if stmt.superclass is not None:
            self.environment = self.environment.enclosing

        self.environment.assign(stmt.name, klass)
        return None

    def visitExpressionStmt(self, stmt: Expression) -> None:
        self.evaluate(stmt.expression)

    def visitFunctionStmt(self, stmt: Function):
        function: LoxFunction = LoxFunction(stmt, self.environment)
        self.environment.define(stmt.name.lexeme, function)

    def visitPrintStmt(self, stmt: Print):
        value: object = self.evaluate(stmt.expression)
        print(self.stringfy(value))

    def visitReturnStmt(self, stmt: Return):
        value: object = None
        if stmt.value is not None:
            value = self.evaluate(stmt.value)
        raise LoxReturn(value)

    def visitVarStmt(self, stmt: Var) -> None:
        value: object = None
        if stmt.initializer is not None:
            value = self.evaluate(stmt.initializer)
        self.environment.define(stmt.name.lexeme, value)

    def visitWhileStmt(self, stmt: While):
        while self.isTruthy(self.evaluate(stmt.condition)):
            self.execute(stmt.body)

    def visitAssignExpr(self, expr: Assign):
        value: object = self.evaluate(expr.value)
        if id(expr) in self.locals:
            distance: int = self.locals[id(expr)]
            self.environment.assignAt(distance, expr.name, value)
        else:
            self.global_env.assign(expr.name, value)
        return value


if __name__ == "__main__":
    vals = [None, False, True, 12, "sgjlaj"]
    for val in vals:
        print(Interpreter.isTruthy(val))
    print("-" * 20)
    print(None == None)
