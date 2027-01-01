"""Chapter 5: search company policies without showing anyone a page they may not open.

    python -m chapters.ch05_policy_search

Two rankings are combined:
  words    BM25, good at exact terms such as "form 16"
  spelling letter-triple overlap, good at typos
In production you would swap the spelling ranker for an embedding model.
Spelling overlap does NOT understand meaning; it only keeps this demo offline.
"""
import math
import re
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Page:
    id: str
    text: str
    groups: frozenset  # who may read it


def words(text):
    return re.findall(r"\w+", text.lower())


def bm25(query, pages, k1=1.5, b=0.75):
    docs = [Counter(words(p.text)) for p in pages]
    lengths = [sum(d.values()) for d in docs]
    average = sum(lengths) / len(lengths)
    scores = {}
    for page, doc, length in zip(pages, docs, lengths):
        score = 0.0
        for term in set(words(query)):
            have = sum(1 for d in docs if term in d)
            if have and term in doc:
                idf = math.log(1 + (len(docs) - have + 0.5) / (have + 0.5))
                tf = doc[term]
                score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * length / average))
        if score > 0:
            scores[page.id] = score
    return sorted(scores, key=scores.get, reverse=True)


def triples(text):
    return Counter(w[i:i + 3] for w in (f" {x} " for x in words(text))
                   for i in range(len(w) - 2))


def spelling(query, pages):
    q = triples(query)
    scores = {}
    for page in pages:
        d = triples(page.text)
        dot = sum(q[t] * d[t] for t in q)
        if dot:
            size = math.sqrt(sum(v * v for v in q.values()) * sum(v * v for v in d.values()))
            scores[page.id] = dot / size
    return sorted(scores, key=scores.get, reverse=True)


def fuse(rankings, k=60):
    """Reciprocal rank fusion: add 1/(k + position) from every list."""
    total = Counter()
    for ranking in rankings:
        for position, page_id in enumerate(ranking, start=1):
            total[page_id] += 1 / (k + position)
    return [page_id for page_id, _ in total.most_common()]


def search(query, pages, user_groups, top=3):
    # Filter FIRST. Filtering after ranking can leak through counts and logs,
    # and can leave the user with an empty page of results.
    allowed = [p for p in pages if p.groups & set(user_groups)]
    if not allowed:
        return []
    return fuse([bm25(query, allowed), spelling(query, allowed)])[:top]


def recall_at(k, questions, pages, user_groups):
    """Share of test questions whose right page is in the top k."""
    hits = sum(answer in search(q, pages, user_groups, k) for q, answer in questions)
    return hits / len(questions)


STAFF, HR = frozenset({"staff"}), frozenset({"hr"})
PAGES = [
    Page("leave", "Earned leave: 18 days a year. Apply two weeks before.", STAFF),
    Page("travel", "Travel claims need bills. Submit reimbursement in 30 days.", STAFF),
    Page("laptop", "Lost laptop: tell IT the same day so the disk can be wiped.", STAFF),
    Page("salary-bands", "Salary bands for every level. Leave and bonus rules.", HR),
]

if __name__ == "__main__":
    for groups in (["staff"], ["staff", "hr"]):
        print(groups, search("salary bands", PAGES, groups))
    print("typo:", search("reimbursment of travell", PAGES, ["staff"]))
