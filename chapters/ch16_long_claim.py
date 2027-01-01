"""Chapter 16: a claim that survives restarts and waits for people."""
import json
import sqlite3


class Waiting(Exception):
    """Nothing to do until an outside answer arrives."""


class Flow:
    def __init__(self, db):
        self.db = db
        db.execute("CREATE TABLE IF NOT EXISTS steps (claim TEXT, name TEXT, result TEXT, "
                   "PRIMARY KEY (claim, name))")
        db.commit()

    def step(self, claim, name, work):
        """Do the work once, save the result, and reuse it after a restart.

        A crash between work() and the save runs work() again, so any step that
        changes the outside world needs the same key every time (chapter 11).
        """
        row = self.db.execute("SELECT result FROM steps WHERE claim = ? AND name = ?",
                              (claim, name)).fetchone()
        if row:
            return json.loads(row[0])
        result = work()
        with self.db:
            self.db.execute("INSERT INTO steps VALUES (?, ?, ?)", (claim, name, json.dumps(result)))
        return result

    def answer(self, claim, name, value):
        """Called by the web page where the surveyor or customer replies."""
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO steps VALUES (?, ?, ?)",
                            (claim, name, json.dumps(value)))


def process(flow, claim, log):
    def read():
        log.append("read documents")
        return {"estimate": 1800}

    def wait():
        raise Waiting("surveyor")

    def pay():
        log.append("pay")
        return "paid"

    facts = flow.step(claim, "read", read)
    try:
        survey = flow.step(claim, "survey", wait)
    except Waiting as who:
        return f"waiting for {who}"
    if not survey["approved"]:
        return "declined by surveyor"
    flow.step(claim, "pay", pay)
    return f"paid {min(facts['estimate'], survey['limit'])}"


if __name__ == "__main__":
    db, log = sqlite3.connect(":memory:"), []
    print("day 1:", process(Flow(db), "C7", log))
    print("day 2, after a restart:", process(Flow(db), "C7", log))
    Flow(db).answer("C7", "survey", {"approved": True, "limit": 1500})
    print("day 9:", process(Flow(db), "C7", log), log)
