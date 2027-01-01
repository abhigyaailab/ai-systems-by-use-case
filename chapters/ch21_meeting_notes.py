"""Chapter 21: join overlapping transcripts and keep only proven action items."""


def join(chunks):
    """chunks = [[(start_second, speaker, words)]] with overlap between them."""
    seen, lines = set(), []
    for line in sorted(line for chunk in chunks for line in chunk):
        if line not in seen:
            seen.add(line)
            lines.append(line)
    return lines


def check_actions(actions, lines):
    """Each action names the second where it was said. Missing facts stay missing."""
    spoken = {second: (speaker, words) for second, speaker, words in lines}
    kept, dropped = [], []
    for a in actions:
        speaker, words = spoken.get(a["at"], (None, ""))
        if not a["quote"] or a["quote"] not in words:
            dropped.append(a["task"])
            continue
        owner = a["owner"] if a["owner"] and (a["owner"] == speaker or a["owner"] in words) else None
        due = a["due"] if a["due"] and a["due"] in words else None
        kept.append({"task": a["task"], "owner": owner, "due": due, "at": a["at"]})
    return kept, dropped


if __name__ == "__main__":
    lines = join([[(10, "Mei", "I will send the budget by Friday")],
                  [(10, "Mei", "I will send the budget by Friday"), (22, "Tom", "Maybe we hire")]])
    print(check_actions([
        {"task": "Send budget", "owner": "Mei", "due": "Friday", "quote": "send the budget", "at": 10},
        {"task": "Hire", "owner": "Tom", "due": "Monday", "quote": "we will hire", "at": 22}], lines))
