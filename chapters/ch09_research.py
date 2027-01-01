"""Chapter 9: refuse to publish a claim that has no checked source."""


def review(claims, sources):
    """claims = [{"text", "support": [(source_id, quote)], "needs": 1 or 2}]"""
    ready, unsupported = [], []
    for claim in claims:
        owners = set()
        for source_id, quote in claim["support"]:
            source = sources.get(source_id)
            if source and quote.strip() and quote in source["text"]:
                owners.add(source["origin"])  # ten copies of one press release count once
        (ready if len(owners) >= claim.get("needs", 1) else unsupported).append(claim["text"])
    return ready, unsupported


def should_continue(new_facts, steps, max_steps=8):
    """Stop when two searches in a row found nothing new, or the limit is reached."""
    return steps < max_steps and not (len(new_facts) >= 2 and new_facts[-2:] == [0, 0])


if __name__ == "__main__":
    sources = {"a": {"origin": "press release", "text": "Sales rose 12% in May."},
               "b": {"origin": "press release", "text": "Sales rose 12% in May, it said."}}
    claim = {"text": "Sales rose 12%.", "needs": 2,
             "support": [("a", "Sales rose 12%"), ("b", "Sales rose 12%")]}
    print(review([claim], sources))
