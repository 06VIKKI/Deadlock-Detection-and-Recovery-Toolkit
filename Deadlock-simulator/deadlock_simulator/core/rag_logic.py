class RAGLogic:
    def __init__(self):
        self.nodes = {}
        self.edges = []  # (from, to)

    def add_process(self, name, pos):
        self.nodes[name] = pos

    def add_resource(self, name, pos):
        self.nodes[name] = pos

    def add_request(self, p, r):
        self.edges.append((p, r))

    def add_allocation(self, r, p):
        self.edges.append((r, p))

    def undo(self):
        if self.edges:
            self.edges.pop()

    def clear(self):
        self.nodes.clear()
        self.edges.clear()

    # -------------------------------
    # Cycle Detection
    # -------------------------------
    def find_cycle(self):
        graph = {}

        for a, b in self.edges:
            graph.setdefault(a, []).append(b)

        visited = set()
        stack = []
        active = set()

        def dfs(node):
            visited.add(node)
            active.add(node)
            stack.append(node)

            for nxt in graph.get(node, []):
                if nxt not in visited:
                    result = dfs(nxt)
                    if result:
                        return result
                elif nxt in active:
                    idx = stack.index(nxt)
                    return stack[idx:]

            active.remove(node)
            stack.pop()
            return None

        for node in self.nodes:
            if node not in visited:
                result = dfs(node)
                if result:
                    return result

        return None

    # -------------------------------
    # Explanation
    # -------------------------------
    def explain_deadlock(self, cycle):
        explanation = []
        explanation.append("A circular wait was detected:")
        explanation.append(" → ".join(cycle))

        explanation.append("\nDeadlock Conditions:")
        explanation.append("1. Mutual Exclusion")
        explanation.append("2. Hold and Wait")
        explanation.append("3. No Preemption")
        explanation.append("4. Circular Wait")

        return "\n".join(explanation)

    # -------------------------------
    # Solutions
    # -------------------------------
    def suggest_solutions(self, cycle):
        solutions = []
        owners = {}

        for r, p in self.edges:
            if r.startswith("R") and p.startswith("P"):
                owners[r] = p

        for node in cycle:
            if node.startswith("R"):
                owner = owners.get(node)
                if owner:
                    solutions.append(f"Ask {owner} to release {node}")
                else:
                    solutions.append(f"Preempt resource {node}")

        procs = [n for n in cycle if n.startswith("P")]
        if procs:
            solutions.append(f"Kill process {procs[-1]}")

        solutions.append("Remove any one edge to break circular wait")

        return solutions

    # -------------------------------
    # INPUT MODE SUPPORT
    # -------------------------------
    def load_from_text(self, raw_text):
        self.clear()
        lines = raw_text.strip().split("\n")

        for line in lines:
            if "->" not in line:
                continue

            a, b = [x.strip() for x in line.split("->")]

            if a not in self.nodes:
                self.nodes[a] = (0, 0)
            if b not in self.nodes:
                self.nodes[b] = (0, 0)

            self.edges.append((a, b))
