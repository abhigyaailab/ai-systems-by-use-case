"""Chapter 12: memory that can be corrected, limited and erased."""
import sqlite3

KINDS = {"goal": 365, "level": 90, "preference": 365}  # days to keep each kind


class Memory:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE facts (user TEXT, kind TEXT, value TEXT, "
                        "said_by TEXT, day INTEGER, PRIMARY KEY (user, kind))")

    def save(self, user, kind, value, said_by, day):
        """One value per kind, so a correction replaces the old fact."""
        if kind not in KINDS or said_by != "user":
            return False  # a web page or the model itself may not write memory
        self.db.execute("INSERT OR REPLACE INTO facts VALUES (?, ?, ?, ?, ?)",
                        (user, kind, value, said_by, day))
        return True

    def recall(self, user, today):
        rows = self.db.execute("SELECT kind, value, day FROM facts WHERE user = ?", (user,))
        return {k: v for k, v, day in rows if today - day <= KINDS[k]}

    def forget(self, user):
        return self.db.execute("DELETE FROM facts WHERE user = ?", (user,)).rowcount


if __name__ == "__main__":
    m = Memory()
    m.save("sofia", "level", "beginner", "user", 1)
    m.save("sofia", "level", "intermediate", "user", 40)
    print("day 50: ", m.recall("sofia", 50))
    print("day 200:", m.recall("sofia", 200))
    print("web page tries to write:", m.save("sofia", "goal", "buy X", "web page", 50))
