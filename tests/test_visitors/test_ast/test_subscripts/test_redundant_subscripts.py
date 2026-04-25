import pytest

from wemake_python_styleguide.violations.consistency import (
    RedundantSubscriptViolation,
)
from wemake_python_styleguide.visitors.ast.subscripts import SubscriptVisitor

usage_template = 'constant[{0}]'


@pytest.mark.parametrize(
    'expression',
    [
        '0:7',
        'None:7',
        '3:None',
        '3:None:2',
        '3:7:None',
        '3:7:1',
    ],
)
def test_one_redundant_subscript(
    assert_errors,
    parse_ast_tree,
    expression,
    default_options,
):
    """Testing that redundant subscripts are forbidden."""
    tree = parse_ast_tree(usage_template.format(expression))

    visitor = SubscriptVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [RedundantSubscriptViolation])


@pytest.mark.parametrize(
    'expression',
    [
        '0:7:1',
        '0:7:None',
        '0:None',
        'None:7:None',
        'None:None',
        '3:None:1',
        ':None:None',
    ],
)
def test_two_redundant_subscript(
    assert_errors,
    parse_ast_tree,
    expression,
    default_options,
):
    """Testing that redundant subscripts are forbidden."""
    tree = parse_ast_tree(usage_template.format(expression))

    visitor = SubscriptVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(
        visitor,
        [
            RedundantSubscriptViolation,
            RedundantSubscriptViolation,
        ],
    )


@pytest.mark.parametrize(
    'expression',
    [
        '0:None:1',
        'None:None:1',
        'None:None:None',
        '0:None:None',
    ],
)
def test_three_redundant_subscript(
    assert_errors,
    parse_ast_tree,
    expression,
    default_options,
):
    """Testing that redundant subscripts are forbidden."""
    tree = parse_ast_tree(usage_template.format(expression))

    visitor = SubscriptVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(
        visitor,
        [
            RedundantSubscriptViolation,
            RedundantSubscriptViolation,
            RedundantSubscriptViolation,
        ],
    )


@pytest.mark.parametrize(
    'expression',
    [
        '5',
        '3:7',
        '3:7:2',
        '3:',
        ':7',
        '3::2',
        '3:7:',
        ':7:2',
        '3::',
        ':7:',
        '::2',
        ':',
        '::',
    ],
)
def test_correct_subscripts(
    assert_errors,
    parse_ast_tree,
    expression,
    default_options,
):
    """Testing that non-redundant subscripts are allowed."""
    tree = parse_ast_tree(usage_template.format(expression))

    visitor = SubscriptVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])


@pytest.mark.parametrize(
    'expression',
    [
        'b"hello"[0:1]',
        'b"test"[0:5]',
        'b"abc"[0:2]',
    ],
)
def test_bytes_slicing_not_redundant(
    assert_errors,
    parse_ast_tree,
    expression,
    default_options,
):
    """Testing that bytes literal slicing is not considered redundant.
    
    For bytes objects:
    - bytes[0] returns int
    - bytes[0:1] returns bytes
    
    They return different types, so [0:1] cannot be replaced with [0].
    """
    tree = parse_ast_tree(expression)

    visitor = SubscriptVisitor(default_options, tree=tree)
    visitor.run()

    # Should have NO violations since bytes[0:1] is not redundant
    assert_errors(visitor, [])


@pytest.mark.parametrize(
    'code',
    [
        'data = b"hello"\ndata[0:1]',
        'value = b"test"\nvalue[0:3]',
    ],
)
def test_bytes_variable_slicing_not_redundant(
    assert_errors,
    parse_ast_tree,
    code,
    default_options,
):
    """Testing that bytes variable slicing is not considered redundant."""
    tree = parse_ast_tree(code)

    visitor = SubscriptVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])


def test_reassigned_bytes_keeps_violation(
    assert_errors,
    parse_ast_tree,
    default_options,
):
    """Testing that reassigned non-bytes variable still triggers violation."""
    tree = parse_ast_tree('data = b"hello"\ndata = [1, 2, 3]\ndata[0:1]')

    visitor = SubscriptVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [RedundantSubscriptViolation])
