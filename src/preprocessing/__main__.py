"""Run from the repository root with python -m src.preprocessing."""
from time import perf_counter

from . import clean, eda, features, integration, inventory, quality, validate
from .io import check_inputs


def main():
    check_inputs()
    start = perf_counter()
    for module in (inventory, quality, clean, integration, eda, features, validate):
        stage = perf_counter()
        print(module.__name__, flush=True)
        module.main()
        print(f"  {perf_counter() - stage:.1f} s", flush=True)
    print(f"Total: {perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
