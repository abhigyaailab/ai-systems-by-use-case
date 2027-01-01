"""Chapter 11: a refund agent that cannot be talked into paying the wrong amount.

    python -m chapters.ch11_refund_agent

The model only PROPOSES a refund. This file decides, records and pays.
All money is in cents, so there are no rounding errors.
"""
import sqlite3
from dataclasses import dataclass

WINDOW_DAYS = 7
AUTO_LIMIT = 100_00  # above $100 a person must approve

SCHEMA = """
CREATE TABLE orders (id TEXT PRIMARY KEY, customer TEXT, paid INTEGER, delivered_day INTEGER);
CREATE TABLE refunds (
    request_id TEXT PRIMARY KEY, order_id TEXT, customer TEXT, amount INTEGER,
    status TEXT CHECK (status IN ('waiting', 'paying', 'paid', 'rejected')),
    approver TEXT);
"""


@dataclass(frozen=True)
class Proposal:
    """All the model is allowed to say."""
    order_id: str
    amount: int


class PaymentTimeout(Exception):
    """We do not know whether the money moved."""


class RefundDesk:
    def __init__(self, db, pay):
        self.db = db    # sqlite3 connection with isolation_level=None
        self.pay = pay  # pay(key, order_id, amount); the same key never pays twice

    def handle(self, request_id, customer, today, proposal):
        """request_id and customer come from the app session, never from the model."""
        self.db.execute("BEGIN IMMEDIATE")  # one writer at a time
        try:
            status = self._record(request_id, customer, today, proposal)
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        return self.finish(request_id) if status == "paying" else status

    def _record(self, request_id, customer, today, p):
        old = self.db.execute("SELECT order_id, customer, amount, status FROM refunds "
                              "WHERE request_id = ?", (request_id,)).fetchone()
        if old:
            same = old[:3] == (p.order_id, customer, p.amount)
            return old[3] if same else "refused: request id already used"
        order = self.db.execute("SELECT paid, delivered_day FROM orders "
                                "WHERE id = ? AND customer = ?",
                                (p.order_id, customer)).fetchone()
        if not order:
            return "refused: order not found"  # same words for "not yours"
        paid, delivered = order
        if delivered is None or not 0 <= today - delivered <= WINDOW_DAYS:
            return "refused: outside the refund window"
        taken = self.db.execute("SELECT COALESCE(SUM(amount), 0) FROM refunds "
                                "WHERE order_id = ? AND status != 'rejected'",
                                (p.order_id,)).fetchone()[0]
        if type(p.amount) is not int or not 0 < p.amount <= paid - taken:
            return "refused: amount is more than is left"
        # Count earlier refunds too, or a big one could be split into small ones.
        status = "waiting" if taken + p.amount > AUTO_LIMIT else "paying"
        self.db.execute("INSERT INTO refunds VALUES (?, ?, ?, ?, ?, NULL)",
                        (request_id, p.order_id, customer, p.amount, status))
        return status

    def decide(self, request_id, approver, approve):
        """Called from the staff screen. The model has no tool for this."""
        changed = self.db.execute(
            "UPDATE refunds SET status = ?, approver = ? WHERE request_id = ? AND status = 'waiting'",
            ("paying" if approve else "rejected", approver, request_id)).rowcount
        if not changed:
            return "refused: nothing is waiting"
        return self.finish(request_id) if approve else "rejected"

    def finish(self, request_id):
        """Safe to call again and again. A timer calls it for rows stuck in 'paying'."""
        order_id, amount, status = self.db.execute(
            "SELECT order_id, amount, status FROM refunds WHERE request_id = ?",
            (request_id,)).fetchone()
        if status != "paying":
            return status
        try:
            self.pay(f"refund-{request_id}", order_id, amount)
        except PaymentTimeout:
            return "paying"  # unknown, so neither "paid" nor "failed"
        self.db.execute("UPDATE refunds SET status = 'paid' WHERE request_id = ?", (request_id,))
        return "paid"


class FakeBank:
    """Pays once per key. Can lose its reply AFTER the money has moved."""
    def __init__(self, lose_replies=0):
        self.done, self.lose_replies = {}, lose_replies

    def pay(self, key, order_id, amount):
        self.done.setdefault(key, amount)
        if self.lose_replies:
            self.lose_replies -= 1
            raise PaymentTimeout


def demo_desk(bank):
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", [
        ("A1", "amara", 40_00, 100), ("A2", "amara", 250_00, 100), ("L1", "leo", 70_00, 100)])
    return RefundDesk(db, bank.pay)


if __name__ == "__main__":
    bank = FakeBank(lose_replies=1)
    desk = demo_desk(bank)
    print("1. normal, reply lost:  ", desk.handle("q1", "amara", 103, Proposal("A1", 40_00)))
    print("2. timer tries again:   ", desk.finish("q1"))
    print("3. asks for it twice:   ", desk.handle("q2", "amara", 103, Proposal("A1", 40_00)))
    print("4. someone else's order:", desk.handle("q3", "amara", 103, Proposal("L1", 70_00)))
    print("5. large refund:        ", desk.handle("q4", "amara", 103, Proposal("A2", 250_00)))
    print("6. staff approve:       ", desk.decide("q4", "kenji", True))
    print("Money sent: $", sum(bank.done.values()) // 100)
