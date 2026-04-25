import ast

from wemake_python_styleguide.logic import source


def is_same_slice(
    iterable: str,
    target: str,
    node: ast.Subscript,
) -> bool:
    """Used to tell when slice is identical to some pair of name/index."""
    return (
        source.node_to_string(node.value) == iterable
        and source.node_to_string(node.slice) == target
    )


def is_bytes_subscript(node: ast.Subscript, tree: ast.AST) -> bool:
    """Tells whether subscript operates on bytes value."""
    if _is_bytes_expr(node.value):
        return True
    if isinstance(node.value, ast.Name):
        return _is_name_assigned_bytes(node.value.id, node.lineno, tree)
    return False


def _is_bytes_expr(node: ast.expr | None) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, bytes)


def _is_before_line(node: ast.AST, line_number: int) -> bool:
    return bool(hasattr(node, 'lineno') and node.lineno < line_number)


def _iter_name_assignments(tree: ast.AST, line_number: int):
    for tree_node in ast.walk(tree):
        if not _is_before_line(tree_node, line_number):
            continue

        if isinstance(tree_node, ast.Assign):
            yield from _assign_targets(tree_node.targets, tree_node.value)

        if isinstance(tree_node, ast.AnnAssign) and isinstance(
            tree_node.target,
            ast.Name,
        ):
            yield tree_node.target.id, _is_bytes_expr(tree_node.value)


def _assign_targets(targets: list[ast.expr], assigned_value: ast.expr):
    is_bytes = _is_bytes_expr(assigned_value)
    for target in targets:
        if isinstance(target, ast.Name):
            yield target.id, is_bytes


def _is_name_assigned_bytes(name: str, line_number: int, tree: ast.AST) -> bool:
    is_bytes = False
    for assigned_name, assigned_is_bytes in _iter_name_assignments(
        tree,
        line_number,
    ):
        if assigned_name == name:
            is_bytes = assigned_is_bytes
    return is_bytes
