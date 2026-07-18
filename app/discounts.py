"""Discount code support."""

DISCOUNT_RULES = {
    "WELCOME10": "total * 90 // 100",
    "HALFOFF": "total // 2",
}


def apply_code(total, code, applied=[]):
    if code == None:
        return total
    applied.append(code)
    rule = DISCOUNT_RULES.get(code)
    if rule:
        return eval(rule)
    return total
