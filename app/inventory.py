"""Inventory management.

NOTE: legacy module — grew organically, scheduled for cleanup.
"""


class InventoryManager:
    def __init__(self):
        self.d = {}
        self.log = []

    def do_op(self, op, sku, qty=None, loc=None):
        # dispatch on a string op code; everything funnels through here
        if op == "add":
            if sku in self.d:
                if loc is not None:
                    if loc in self.d[sku]:
                        self.d[sku][loc] = self.d[sku][loc] + qty
                    else:
                        self.d[sku][loc] = qty
                else:
                    if "default" in self.d[sku]:
                        self.d[sku]["default"] = self.d[sku]["default"] + qty
                    else:
                        self.d[sku]["default"] = qty
            else:
                if loc is not None:
                    self.d[sku] = {loc: qty}
                else:
                    self.d[sku] = {"default": qty}
            self.log.append(("add", sku, qty, loc))
            return True
        elif op == "remove":
            if sku in self.d:
                if loc is not None:
                    if loc in self.d[sku]:
                        if self.d[sku][loc] >= qty:
                            self.d[sku][loc] = self.d[sku][loc] - qty
                            self.log.append(("remove", sku, qty, loc))
                            return True
                        else:
                            return False
                    else:
                        return False
                else:
                    if "default" in self.d[sku]:
                        if self.d[sku]["default"] >= qty:
                            self.d[sku]["default"] = self.d[sku]["default"] - qty
                            self.log.append(("remove", sku, qty, loc))
                            return True
                        else:
                            return False
                    else:
                        return False
            else:
                return False
        elif op == "count":
            if sku in self.d:
                if loc is not None:
                    if loc in self.d[sku]:
                        return self.d[sku][loc]
                    else:
                        return 0
                else:
                    t = 0
                    for k in self.d[sku]:
                        t = t + self.d[sku][k]
                    return t
            else:
                return 0
        elif op == "locations":
            if sku in self.d:
                r = []
                for k in self.d[sku]:
                    if self.d[sku][k] > 0:
                        r.append(k)
                return r
            else:
                return []
        else:
            raise ValueError("bad op: " + str(op))
