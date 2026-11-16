FUNCTIONS = ["+", "-", "*", "%"]


class Node:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right

    def is_function(self) -> bool:
        return self.value in FUNCTIONS

    def evaluate(self, x: float) -> float:
        """Work out the tree's value for a given x, bottom-up."""
        if self.value == "x":
            return x
        if not self.is_function():
            return self.value                 # a numeric constant

        a = self.left.evaluate(x)
        b = self.right.evaluate(x)
        if self.value == "+":
            return a + b
        if self.value == "-":
            return a - b
        if self.value == "*":
            return a * b
        # "%" is protected division: dividing by 0 returns 1, so every tree can be evaluated (closure)
        return 1.0 if b == 0 else a / b

    def copy(self) -> "Node":
        if not self.is_function():
            return Node(self.value)
        return Node(self.value, self.left.copy(), self.right.copy())

    def nodes(self) -> list:
        """Every node in the tree (used to pick crossover/mutation points)."""
        if not self.is_function():
            return [self]
        return [self] + self.left.nodes() + self.right.nodes()

    def depth(self) -> int:
        """A single terminal has depth 0."""
        if not self.is_function():
            return 0
        return 1 + max(self.left.depth(), self.right.depth())

    def size(self) -> int:
        return len(self.nodes())

    def replace_with(self, other: "Node") -> None:
        """Overwrite this node with a copy of `other`.
        Changing the node in place means we don't need to know its parent to swap subtrees."""
        new = other.copy()
        self.value, self.left, self.right = new.value, new.left, new.right

    def __str__(self) -> str:
        if not self.is_function():
            return str(self.value)
        return f"({self.left} {self.value} {self.right})"
