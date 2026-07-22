"""Simple, safe calculator.

Provides a `calculate(expr: str) -> float` function and a small
interactive CLI when run as a script.

The evaluator uses Python's AST to allow only numeric literals and
basic arithmetic operators (+, -, *, /, //, %, **). No names or
function calls are permitted, making it safe from arbitrary code
execution.
"""

import ast
import operator as _op
from typing import Union

Number = Union[int, float]

_BINARY_OPS = {
	ast.Add: _op.add,
	ast.Sub: _op.sub,
	ast.Mult: _op.mul,
	ast.Div: _op.truediv,
	ast.FloorDiv: _op.floordiv,
	ast.Mod: _op.mod,
	ast.Pow: _op.pow,
}


def _eval(node: ast.AST) -> Number:
	if isinstance(node, ast.Expression):
		return _eval(node.body)

	if isinstance(node, ast.Constant):  # Python 3.8+
		if isinstance(node.value, (int, float)):
			return node.value
		raise ValueError("Unsupported constant")

	if isinstance(node, ast.Num):  # older AST node
		return node.n

	if isinstance(node, ast.BinOp):
		left = _eval(node.left)
		right = _eval(node.right)
		op_type = type(node.op)
		func = _BINARY_OPS.get(op_type)
		if func is None:
			raise ValueError("Unsupported binary operator")
		return func(left, right)

	if isinstance(node, ast.UnaryOp):
		operand = _eval(node.operand)
		if isinstance(node.op, ast.UAdd):
			return +operand
		if isinstance(node.op, ast.USub):
			return -operand
		raise ValueError("Unsupported unary operator")

	raise ValueError("Unsupported expression")


def calculate(expr: str) -> float:
	"""Evaluate an arithmetic expression and return a float/int result.

	Raises ValueError for invalid or unsafe expressions.
	"""
	if not isinstance(expr, str):
		raise TypeError("Expression must be a string")
	parsed = ast.parse(expr, mode="eval")
	return _eval(parsed)


def _cli() -> None:
	banner = "Simple calculator. Type 'quit' or 'exit' to stop."
	print(banner)
	while True:
		try:
			s = input("> ").strip()
		except (EOFError, KeyboardInterrupt):
			print()
			break

		if not s:
			continue
		if s.lower() in ("quit", "exit"):
			break
		if s.lower() in ("help", "?"):
			print("Enter expressions using + - * / ** % // and parentheses.")
			continue

		try:
			result = calculate(s)
		except Exception as exc:  # show friendly error
			print("Error:", exc)
		else:
			print(result)


if __name__ == "__main__":
	_cli()

