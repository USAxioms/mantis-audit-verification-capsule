import ast
import copy
import types

CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
BIN = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.FloorDiv, ast.FloorDiv: ast.Mult}


class Enum(ast.NodeVisitor):
    def __init__(self):
        self.sites = []

    def visit_Compare(self, n):
        guard = isinstance(n.left, ast.Name) and n.left.id == "__name__"
        if not guard:
            for i, op in enumerate(n.ops):
                if type(op) in CMP:
                    self.sites.append(("cmp", n, i))
        self.generic_visit(n)

    def visit_BinOp(self, n):
        if type(n.op) in BIN:
            self.sites.append(("bin", n, 0))
        self.generic_visit(n)

    def visit_Constant(self, n):
        if isinstance(n.value, bool):
            self.sites.append(("bool", n, 0))
        elif isinstance(n.value, int):
            self.sites.append(("int", n, 0))

    def visit_BoolOp(self, n):
        self.sites.append(("boolop", n, 0))
        self.generic_visit(n)


def _count(tree):
    e = Enum()
    e.visit(tree)
    return len(e.sites)


def _mutant(tree, k):
    t = copy.deepcopy(tree)
    e = Enum()
    e.visit(t)
    kind, node, i = e.sites[k]
    if kind == "cmp":
        node.ops[i] = CMP[type(node.ops[i])]()
    elif kind == "bin":
        node.op = BIN[type(node.op)]()
    elif kind == "bool":
        node.value = not node.value
    elif kind == "int":
        node.value = node.value + 1
    else:
        node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
    ast.fix_missing_locations(t)
    return t, getattr(node, "lineno", 0)


def gate(src_path, runner):
    with open(src_path, encoding="utf-8") as fh:
        src = fh.read()
    tree = ast.parse(src)

    def run_mod(t):
        m = types.ModuleType("mut_target")
        exec(compile(t, "mut_target", "exec"), m.__dict__)
        runner(m)

    run_mod(tree)
    total = _count(copy.deepcopy(tree))
    killed = 0
    survivors = []
    for k in range(total):
        t, line = _mutant(tree, k)
        try:
            run_mod(t)
            survivors.append((k, line, src.splitlines()[line - 1].strip()))
        except BaseException:
            killed += 1
    return killed, total, survivors
