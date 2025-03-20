# lox 编译器
import sys
from token_type import TokenType
from scanner import Scanner


# 全局变量指示是否有错误
hadError = False


def runFile(filename: str):
    content = ""
    with open(filename) as file:
        content = file.read()
    run(content)

    if hadError:
        exit(65)


def runPrompt():
    while True:
        try:
            line = input(">> ")
        except EOFError:
            print("\nEOF Quit")
            break
        run(line)
        # REPL内即使错误也不中止程序
        global hadError
        hadError = False


def run(content: str):
    scanner = Scanner(content)
    tokens = scanner.scanTokens()
    print(tokens)


if __name__ == "__main__":
    argc = len(sys.argv)
    if argc > 2:
        print("usage: lox.py [source_file]")
        exit(64)
    elif argc == 2:
        filename = sys.argv[1]
        runFile(filename)
    else:
        runPrompt()
