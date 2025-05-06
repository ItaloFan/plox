# 生成AST代码文件的脚本
import sys, re, typing


# 驼峰转下划线
def camel_to_snake(s: str):
    s1 = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", s)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def defineAST(outputDir: str, baseName: str, types: list[str]):
    path = outputDir + "/" + camel_to_snake(baseName) + ".py"
    with open(path, "w") as f:
        f.write("# Generate by tool/generate_ast.py\n")
        f.write("# Don't modify directly! \n")
        f.write("from __future__ import annotations\n")  # 避免type hint 出现未定义错误
        if baseName == "Expr":
            f.write("from lox_token import Token\n\n\n")
        elif baseName == "Stmt":
            f.write("from lox_token import Token\n")
            f.write("from expr import Variable\n")
            f.write("from expr import Expr\n\n\n")
        # 基类
        f.write("class " + baseName + ":\n")
        f.write(f"\tdef accept(self, visitor: Visitor):\n")
        f.write('\t\tprint("Virtual!")\n')
        f.write("\n\n")

        defineVisitor(f, baseName, types)

        # 子类
        for type in types:
            className = type.split("|")[0].strip()
            fields = type.split("|")[1].strip()
            defineType(f, baseName, className, fields)


# Visitor设计模式
def defineVisitor(file: typing.TextIO, baseName: str, types: list[str]):
    file.write("class Visitor:\n")
    for type in types:
        typeName = type.split("|")[0].strip()
        file.write(
            f"\tdef visit{typeName}{baseName}(self, {baseName.lower()}: {typeName}):\n"
        )
        file.write("\t\tpass\n\n")
    file.write("\n")


def defineType(file: typing.TextIO, baseName: str, className: str, fields: str):
    file.write(f"class {className}({baseName}):\n")
    file.write(f"\tdef __init__(self, {fields}):\n")
    field_list = [_.strip() for _ in fields.split(",")]
    for field in field_list:
        file.write(f"\t\tself.{field} = {field.split(':')[0].strip()}\n")
    file.write("\n")
    file.write(f"\tdef accept(self, visitor: Visitor):\n")
    file.write(f"\t\treturn visitor.visit{className}{baseName}(self)\n")
    file.write("\n\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: generate_ast.py <output directory>")
        sys.exit(64)
    outputDir = sys.argv[1]
    defineAST(
        outputDir,
        "Expr",
        [
            "Assign     | name: Token, value: Expr",
            "Binary     | left: Expr, operator: Token, right: Expr",
            "Call       | callee: Expr, paren: Token, arguments: list[Expr]",
            "Get        | _object: Expr, name: Token",
            "Grouping   | expression: Expr",
            "Literal    | value: object",
            "Logical    | left: Expr, operator: Token, right: Expr",
            "Set        | _object: Expr, name: Token, value: Expr",
            "Super      | keyword: Token, method: Token",
            "This       | keyword: Token",
            "Unary      | operator: Token, right: Expr",
            "Variable   | name: Token",
        ],
    )
    defineAST(
        outputDir,
        "Stmt",
        [
            "Block      | statements: list[Stmt]",
            "Class      | name: Token, superclass: Variable, methods: list[Function]",
            "Expression | expression: Expr",
            "Function   | name: Token, params: list[Token], body: list[Stmt]",
            "If         | condition: Expr, thenBranch: Stmt, elseBranch: Stmt",
            "Print      | expression: Expr",
            "Return     | keyword: Token, value: Expr",
            "Var        | name: Token, initializer: Expr",
            "While      | condition: Expr, body: Stmt",
        ],
    )
