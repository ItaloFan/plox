# pass和interpret之间
import expr, stmt
from interpreter import Interpreter
from expr import *
from stmt import *
from enum import Enum, auto, unique


@unique
class FunctionType(Enum):
    NONE = auto()
    FUNCTION = auto()
    INITIALIZER = auto()
    METHOD = auto()


@unique
class ClassType(Enum):
    NONE = auto()
    CLASS = auto()
    SUBCLASS = auto()


class Resolver(expr.Visitor, stmt.Visitor):
    def __init__(self, interpreter: Interpreter):
        self.interpreter: Interpreter = interpreter
        self.scopes: list[dict[str, bool]] = []
        self.currentFunction: FunctionType = FunctionType.NONE
        self.currentClass: ClassType = ClassType.NONE

    def visitBlockStmt(self, stmt: Block):
        self.beginScope()
        self.resolve(stmt.statements)
        self.endScope()
        return None

    def visitClassStmt(self, stmt: Class):
        enclosingClass = self.currentClass
        self.currentClass = ClassType.CLASS

        self.declare(stmt.name)
        self.define(stmt.name)

        if (
            stmt.superclass is not None
            and stmt.name.lexeme == stmt.superclass.name.lexeme
        ):
            from lox import Lox

            Lox.error_info(stmt.superclass.name, "A class can't inherit from itself.")
        if stmt.superclass is not None:
            self.currentClass = ClassType.SUBCLASS
            self.resolveExpr(stmt.superclass)

        if stmt.superclass is not None:
            self.beginScope()
            self.scopes[-1]["super"] = True

        self.beginScope()
        self.scopes[-1]["this"] = True
        for method in stmt.methods:
            declaration: FunctionType = FunctionType.METHOD
            # 初始化函数不能有返回值
            if method.name.lexeme == "init":
                declaration = FunctionType.INITIALIZER
            self.resolveFunction(method, declaration)
        self.endScope()

        if stmt.superclass is not None:
            self.endScope()

        self.currentClass = enclosingClass
        return None

    def visitExpressionStmt(self, stmt: Expression):
        self.resolveExpr(stmt.expression)
        return None

    def visitFunctionStmt(self, stmt: Function):
        self.declare(stmt.name)
        self.define(stmt.name)
        self.resolveFunction(stmt, FunctionType.FUNCTION)
        return None

    def visitIfStmt(self, stmt: If):
        self.resolveExpr(stmt.condition)
        self.resolveStmt(stmt.thenBranch)
        if stmt.elseBranch is not None:
            self.resolveStmt(stmt.elseBranch)
        return None

    def visitPrintStmt(self, stmt: Print):
        self.resolveExpr(stmt.expression)
        return None

    def visitReturnStmt(self, stmt: Return):
        from lox import Lox

        if self.currentFunction == FunctionType.NONE:
            Lox.error_info(stmt.keyword, "Can't return from top-level code.")
        if stmt.value is not None:
            if self.currentFunction == FunctionType.INITIALIZER:
                Lox.error(stmt.keyword, "Can't return a value from an initializer.")
            self.resolveExpr(stmt.value)
        return None

    def visitVarStmt(self, stmt: Var):
        self.declare(stmt.name)
        if stmt.initializer is not None:
            self.resolveExpr(stmt.initializer)
        self.define(stmt.name)
        return None

    def visitWhileStmt(self, stmt: While):
        self.resolveExpr(stmt.condition)
        self.resolveStmt(stmt.body)
        return None

    def visitVariableExpr(self, expr: Variable):
        if (
            len(self.scopes) > 0
            and expr.name.lexeme in self.scopes[-1]
            and self.scopes[-1][expr.name.lexeme] == False
        ):
            from lox import Lox

            Lox.error_info(
                expr.name, "Can't read local variable in its own initializer."
            )
        self.resolveLocal(expr, expr.name)
        return None

    def visitAssignExpr(self, expr: Assign):
        self.resolveExpr(expr.value)
        self.resolveLocal(expr, expr.name)
        return None

    def visitBinaryExpr(self, expr: Binary):
        self.resolveExpr(expr.left)
        self.resolveExpr(expr.right)
        return None

    def visitCallExpr(self, expr: Call):
        self.resolveExpr(expr.callee)
        for argument in expr.arguments:
            self.resolveExpr(argument)
        return None

    def visitGetExpr(self, expr: Get):
        self.resolveExpr(expr._object)
        return None

    def visitGroupingExpr(self, expr: Grouping):
        self.resolveExpr(expr.expression)
        return None

    def visitLiteralExpr(self, expr: Literal):
        return None

    def visitLogicalExpr(self, expr: Logical):
        self.resolveExpr(expr.left)
        self.resolveExpr(expr.right)
        return None

    def visitSetExpr(self, expr: Set):
        self.resolveExpr(expr._object)
        self.resolveExpr(expr.value)
        return None

    def visitSuperExpr(self, expr: Super):
        from lox import Lox

        if self.currentClass == ClassType.NONE:
            Lox.error_info(expr.keyword, "Can't use 'super' outside of a class.")
        elif self.currentClass != ClassType.SUBCLASS:
            Lox.error_info(
                expr.keyword, "Can't use 'super' in a class with no superclass."
            )
        self.resolveLocal(expr, expr.keyword)
        return None

    def visitThisExpr(self, expr: This):
        if self.currentClass != ClassType.CLASS:
            from lox import Lox

            Lox.error_info(expr.keyword, "Can't use 'this' outside of a class.")
        self.resolveLocal(expr, expr.keyword)
        return None

    def visitUnaryExpr(self, expr: Unary):
        self.resolveExpr(expr.right)
        return None

    def resolveStmt(self, stmt: Stmt):
        stmt.accept(self)

    def resolveExpr(self, expr: Expr):
        expr.accept(self)

    def resolve(self, statements: list[Stmt]):
        for statement in statements:
            self.resolveStmt(statement)

    def resolveFunction(self, function: Function, _type: FunctionType):
        enclosingFunction: FunctionType = self.currentFunction
        self.currentFunction = _type
        self.beginScope()
        for param in function.params:
            self.declare(param)
            self.define(param)
        self.resolve(function.body)
        self.endScope()
        self.currentFunction = enclosingFunction

    def beginScope(self):
        self.scopes.append({})

    def endScope(self):
        self.scopes.pop()

    def declare(self, name: Token):
        if len(self.scopes) == 0:
            return
        scope: dict[str, bool] = self.scopes[-1]
        if name.lexeme in scope:
            from lox import Lox

            Lox.error_info(name, "Already a variable with this name in this scope.")
        scope[name.lexeme] = False

    def define(self, name: Token):
        if len(self.scopes) == 0:
            return
        scope: dict[str, bool] = self.scopes[-1]
        scope[name.lexeme] = True

    def resolveLocal(self, expr: Expr, name: Token):
        for i in range(len(self.scopes) - 1, -1, -1):
            if name.lexeme in self.scopes[i]:
                self.interpreter.resolve(expr, len(self.scopes) - 1 - i)
                return
