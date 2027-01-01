"""Chapter 26: a night job that can stop and carry on."""
import hashlib
import sqlite3


def key_for(text, version):
    return hashlib.sha256(f"{version}\n{text}".encode()).hexdigest()


class Batch:
    def __init__(self, db, version, max_tries=3):
        self.db, self.version, self.max_tries = db, version, max_tries
        db.execute("CREATE TABLE IF NOT EXISTS work (key TEXT PRIMARY KEY, text TEXT, "
                   "tries INTEGER DEFAULT 0, result TEXT)")

    def add(self, texts):
        with self.db:
            self.db.executemany("INSERT OR IGNORE INTO work (key, text) VALUES (?, ?)",
                                [(key_for(t, self.version), t) for t in texts])

    def run(self, work, limit=None):
        rows = self.db.execute("SELECT key, text FROM work WHERE result IS NULL AND tries < ? "
                               "ORDER BY key", (self.max_tries,)).fetchall()
        for key, text in rows[:limit]:
            with self.db:
                self.db.execute("UPDATE work SET tries = tries + 1 WHERE key = ?", (key,))
            try:
                result = work(text)
            except Exception:
                continue  # one bad document must not stop the other 999,999
            with self.db:
                self.db.execute("UPDATE work SET result = ? WHERE key = ?", (result, key))

    def report(self):
        done, stuck, todo = self.db.execute(
            "SELECT COALESCE(SUM(result IS NOT NULL), 0), "
            "COALESCE(SUM(result IS NULL AND tries >= ?), 0), "
            "COALESCE(SUM(result IS NULL AND tries < ?), 0) FROM work",
            (self.max_tries, self.max_tries)).fetchone()
        return {"done": done, "needs a person": stuck, "to do": todo}


def rate_needed(documents, tokens_each, hours):
    return documents * tokens_each / (hours * 3600)


if __name__ == "__main__":
    def work(text):
        if text == "broken":
            raise ValueError
        return text.upper()

    b = Batch(sqlite3.connect(":memory:"), "prompt-v1")
    b.add(["a", "b", "broken", "a"])
    b.run(work, limit=1)
    print("stopped early:", b.report())
    for _ in range(3):
        b.run(work)
    print("finished:     ", b.report())
    print(f"{rate_needed(1_000_000, 2000, 8):,.0f} tokens a second")
