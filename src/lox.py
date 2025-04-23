# lox 编译器
import sys
from token_type import TokenType
from scanner import Scanner
from lox_global import Static
from lox_token import Token
from parser import Parser
from runtime_error import RuntimeError
from interpreter import Interpreter
from resolver import Resolver


class Lox:
    def __init__(self):
        self.interpreter = Interpreter()

    def runFile(self, filename: str):
        content = ""
        with open(filename) as file:
            content = file.read()
        self.run(content)

        if Static.hadError:
            exit(65)
        if Static.hadRuntimeError:
            exit(70)

    def runPrompt(self):
        while True:
            try:
                line = input(">> ")
            except EOFError:
                print("\nEOF Quit")
                break
            self.run(line)
            # REPL内即使错误也不中止程序
            Static.hadError = False
            Static.hadRuntimeError = False

    def run(self, content: str):
        scanner = Scanner(content)
        tokens = scanner.scanTokens()
        parser = Parser(tokens)
        statements = parser.parse()
        if Static.hadError:
            return
        resolver: Resolver = Resolver(self.interpreter)
        resolver.resolve(statements)
        if Static.hadError:
            return
        self.interpreter.interpret(statements)

    # 错误处理
    @staticmethod
    def error(line: int, message: str) -> None:
        Lox.report(line, "", message)

    @staticmethod
    def report(line: int, where: str, message: str) -> None:
        print("[line " + str(line) + "] Error" + where + ": " + message)

        Static.hadError = True

    @staticmethod
    def error_info(token: Token, message: str):
        if token.type == TokenType.EOF:
            Lox.report(token.line, " at end", message)
        else:
            Lox.report(token.line, f" at '{token.lexeme}'", message)

    @staticmethod
    def runtimeError(error: RuntimeError):
        print(f"{error}\n[line {error.token.line}]")
        Static.hadRuntimeError = True


if __name__ == "__main__":
    argc = len(sys.argv)
    lox = Lox()
    if argc > 2:
        print("usage: lox.py [source_file]")
        exit(64)
    elif argc == 2:
        filename = sys.argv[1]
        lox.runFile(filename)
    else:
        lox.runPrompt()
