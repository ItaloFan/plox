from expr import Expr, Binary, Grouping, Literal, Unary, Variable, Assign
from token_type import TokenType
from runtime_error import RuntimeError
from lox_token import Token
from stmt import Stmt, Expression, Print, Var, Block
from environment import Environment
import expr, stmt


# 包含expression和statement两类visitor
class Interpreter(expr.Visitor, stmt.Visitor):
    def __init__(self):
        self.environment = Environment()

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
        return self.environment.get(expr.name)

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

    def executeBlock(self, statements: list[Stmt], environment: Environment):
        previous: Environment = self.environment
        try:
            self.environment = environment
            for stmt in statements:
                self.execute(stmt)
        finally:
            self.environment = previous

    def visitBlockStmt(self, stmt: Block) -> None:
        self.executeBlock(stmt.statements, Environment(self.environment))

    def visitExpressionStmt(self, stmt: Expression) -> None:
        self.evaluate(stmt.expression)

    def visitPrintStmt(self, stmt: Print):
        value: object = self.evaluate(stmt.expression)
        print(self.stringfy(value))

    def visitVarStmt(self, stmt: Var) -> None:
        value: object = None
        if stmt.initializer is not None:
            value = self.evaluate(stmt.initializer)
        self.environment.define(stmt.name.lexeme, value)

    def visitAssignExpr(self, expr: Assign):
        value: object = self.evaluate(expr.value)
        self.environment.assign(expr.name, value)
        return value


if __name__ == "__main__":
    vals = [None, False, True, 12, "sgjlaj"]
    for val in vals:
        print(Interpreter.isTruthy(val))
    print("-" * 20)
    print(None == None)
