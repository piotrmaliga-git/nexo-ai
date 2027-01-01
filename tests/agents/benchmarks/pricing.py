"""Shipping quote in cents for a non-negative subtotal."""

import sys


def shipping(subtotal, express):
    if express:
        return 1200
    return 0 if subtotal > 5000 else 500


if __name__ == "__main__":
    print(shipping(int(sys.argv[1]), sys.argv[2:] == ["express"]))
