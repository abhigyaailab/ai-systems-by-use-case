"""Chapter 31: send less personal data, and delete all of it when asked."""
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?<!\w)\+?\d(?:[\s-]?\d){8,13}(?!\w)")


def hide(text):
    """Swap emails and phones for labels. Patterns miss things, such as names."""
    found = {}

    def swap(kind):
        def inner(match):
            for label, value in found.items():
                if value == match.group():
                    return label
            label = f"[{kind}_{len(found) + 1}]"
            found[label] = match.group()
            return label
        return inner

    return PHONE.sub(swap("PHONE"), EMAIL.sub(swap("EMAIL"), text)), found


def show(text, found):
    for label, value in found.items():
        text = text.replace(label, value)
    return text


def erase(person, stores):
    """stores = {name: function that deletes and returns what is LEFT}."""
    report = {}
    for name, delete in stores.items():
        try:
            report[name] = "erased" if delete(person) == 0 else "still has data"
        except Exception:
            report[name] = "failed, try again"
    return report, all(v == "erased" for v in report.values())


if __name__ == "__main__":
    safe, found = hide("Call +44 20 7946 0958 or write to ana@example.com")
    print(safe)
    print(show("I wrote to [EMAIL_1].", found))
    print(erase("u1", {"database": lambda p: 0, "search index": lambda p: 2}))
