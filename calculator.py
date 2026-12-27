"""A small command-line calculator."""

import argparse


def calculate(operation: str, first: float, second: float) -> float:
    """Perform a basic arithmetic operation on two numbers."""
    if operation == "add":
        return first + second
    if operation == "subtract":
        return first - second
    if operation == "multiply":
        return first * second
    if operation == "divide":
        if second == 0:
            raise ValueError("Cannot divide by zero")
        return first / second
    raise ValueError(f"Unknown operation: {operation}")


def main() -> None:
    parser = argparse.ArgumentParser(description="A simple Python calculator")
    parser.add_argument("operation", choices=("add", "subtract", "multiply", "divide"))
    parser.add_argument("first", type=float)
    parser.add_argument("second", type=float)
    args = parser.parse_args()

    try:
        print(calculate(args.operation, args.first, args.second))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
