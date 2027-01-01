"""Chapter 8: clean text from many languages and find the weak one."""
import unicodedata
from collections import defaultdict


def clean(text):
    """Same letters, same form: full-width digits and split accents become one style."""
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def scripts(text):
    """Writing systems used. A script is not a language: French and Vietnamese share one."""
    return {unicodedata.name(c, "UNKNOWN").split()[0] for c in text if c.isalpha()}


def digits(text):
    """Turn any script's digits into 0-9, so an order number can be looked up."""
    return "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in text)


def weakest(results, minimum=30):
    """results = [(language, passed)]. Groups that are too small are listed, not scored."""
    groups = defaultdict(list)
    for language, passed in results:
        groups[language].append(bool(passed))
    small = sorted(k for k, v in groups.items() if len(v) < minimum)
    rates = {k: sum(v) / len(v) for k, v in groups.items() if len(v) >= minimum}
    worst = min(rates, key=rates.get) if rates else None
    return worst, rates, small


if __name__ == "__main__":
    print(scripts("Mera order कहाँ है?"), digits("طلب ١٢٣٤"))
    data = [("English", i < 96) for i in range(100)] + [("Arabic", i < 35) for i in range(50)]
    print(weakest(data)[:2], "overall:", sum(p for _, p in data) / len(data))
