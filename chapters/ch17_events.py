"""Chapter 17: handle events that arrive twice, late or in a circle."""
import sqlite3


class Inbox:
    def __init__(self):
        self.db = sqlite3.connect(":memory:", isolation_level=None)
        self.db.executescript("CREATE TABLE seen (event_id TEXT PRIMARY KEY);"
                              "CREATE TABLE latest (thing TEXT PRIMARY KEY, version INTEGER);"
                              "CREATE TABLE jobs (event_id TEXT PRIMARY KEY, thing TEXT);")

    def receive(self, event, me="stock-agent", max_hops=3):
        if event["caused_by"] == me or event["hops"] >= max_hops:
            return "ignored: loop"
        self.db.execute("BEGIN IMMEDIATE")
        try:
            result = self._store(event)
            self.db.execute("COMMIT")
            return result
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def _store(self, e):
        # "Seen", "latest" and the job are saved together or not at all.
        if not self.db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (e["id"],)).rowcount:
            return "ignored: duplicate"
        row = self.db.execute("SELECT version FROM latest WHERE thing = ?", (e["thing"],)).fetchone()
        if row and e["version"] <= row[0]:
            return "ignored: old news"
        self.db.execute("INSERT OR REPLACE INTO latest VALUES (?, ?)", (e["thing"], e["version"]))
        self.db.execute("INSERT INTO jobs VALUES (?, ?)", (e["id"], e["thing"]))
        return "job created"


if __name__ == "__main__":
    box = Inbox()
    e = {"id": "e2", "thing": "lamp", "version": 2, "caused_by": "shop", "hops": 0}
    print(box.receive(e))
    print(box.receive(e))
    print(box.receive({**e, "id": "e1", "version": 1}))
    print(box.receive({**e, "id": "e3", "version": 3, "caused_by": "stock-agent"}))
