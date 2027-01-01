"""Chapter 7: run SQL written by a model without trusting it."""
import sqlite3
import time

ALLOWED = {"my_orders"}          # a view that holds only this customer's rows
FUNCTIONS = {"sum", "count", "avg", "min", "max", "round", "lower", "upper", "date"}


def open_for(source, customer):
    """Copy one customer's rows into a small separate database."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE my_orders (id TEXT, day TEXT, amount INTEGER)")
    db.executemany("INSERT INTO my_orders VALUES (?, ?, ?)", source.execute(
        "SELECT id, day, amount FROM orders WHERE customer = ?", (customer,)).fetchall())
    db.commit()

    def guard(action, a, b, *_):
        if action == sqlite3.SQLITE_SELECT:
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ and a in ALLOWED:
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_FUNCTION and b in FUNCTIONS:
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    db.set_authorizer(guard)
    return db


def ask(db, sql, max_rows=100, seconds=1.0):
    stop = time.monotonic() + seconds
    db.set_progress_handler(lambda: time.monotonic() > stop, 1000)
    try:
        rows = db.execute(sql).fetchmany(max_rows + 1)
    except (sqlite3.Error, sqlite3.Warning) as error:
        return {"error": str(error)}
    return {"rows": rows[:max_rows], "cut_short": len(rows) > max_rows}


def demo_source():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (id TEXT, customer TEXT, day TEXT, amount INTEGER)")
    db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", [
        ("1", "amara", "2027-01-02", 40_00), ("2", "amara", "2027-01-09", 60_00),
        ("3", "leo", "2027-01-05", 900_00)])
    return db


if __name__ == "__main__":
    db = open_for(demo_source(), "amara")
    for sql in ("SELECT sum(amount) FROM my_orders", "DROP TABLE my_orders",
                "SELECT * FROM sqlite_master"):
        print(sql, "->", ask(db, sql))
