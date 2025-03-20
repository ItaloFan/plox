# 错误处理
def error(line: int, message: str) -> None:
    report(line, "", message)


def report(line: int, where: str, message: str) -> None:
    print("[line " + str(line) + "] Error" + where + ": " + message)
    global hadError
    hadError = True
