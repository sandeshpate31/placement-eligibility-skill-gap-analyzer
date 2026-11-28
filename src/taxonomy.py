"""Recursive functions for nested skill categories.

Example (Programming -> Python -> FastAPI):

    {"Programming": {"Python": {"FastAPI": {}, "NumPy": {}}, "Java": {}}}

BASE CASE: a category with NO children (an empty dict {}) has nothing left to
go into, so the function stops and returns. Without a base case the function
would call itself forever and Python would raise RecursionError.
"""


def count_skills(category):
    """Count every skill/category name inside `category` (all levels)."""
    if not category:  # base case: empty category -> nothing to count
        return 0
    total = 0
    for children in category.values():
        total += 1 + count_skills(children)  # this name + everything below it
    return total


def tree_lines(category, level=0):
    """Return the nested categories as indented text lines."""
    lines = []  # base case: an empty category gives an empty list
    for name, children in category.items():
        lines.append("    " * level + "- " + name)
        lines.extend(tree_lines(children, level + 1))  # go one level deeper
    return lines


def validate_taxonomy(node, path="root"):
    """Check recursively that every level is a dict. Return None if fine,
    otherwise a short message describing the first problem."""
    if not isinstance(node, dict):
        return f"'{path}' must be an object (use {{}} for a skill with no children)"
    for name, children in node.items():
        problem = validate_taxonomy(children, f"{path} > {name}")
        if problem:
            return problem
    return None
