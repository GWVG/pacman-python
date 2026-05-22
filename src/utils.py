def print_warnings(warnings: list[str]) -> None:
    """Print a list of warnings to stdout with a [WARN] prefix."""
    for w in warnings:
        print(f"[WARN] {w}")
