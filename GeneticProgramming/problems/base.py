from ..node import Node


class Problem:
    terminals: list   # e.g. ["x"]; the function set is shared, see node.FUNCTIONS

    def evaluate(self, tree: Node) -> float:
        """Return fitness where bigger is better (like the GA)."""
        raise NotImplementedError

    def solved(self, tree: Node) -> bool:
        """Success predicate: stop the run early if this returns True."""
        return False
