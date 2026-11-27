import ast
import sys


def run():
    return ast.literal_eval(sys.argv[1])
