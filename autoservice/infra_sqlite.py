import sqlite3
from contextlib import contextmanager
from typing import Iterable
from .domain import Appointment, Invoice, Client
from .ports import Repository

DDL = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS client(
  id INTEGER PRIMARY KEY,
  email TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS appointment(
  id INTEGER PRIMARY KEY,
  client_id INTEGER NOT NULL,
  when_ts TEXT NOT NULL,
  notes TEXT NOT NULL DEFAULT '',
  FOREIGN KEY(client_id) REFERENCES client(id) ON DELETE RESTRICT
);
CREATE TABLE IF NOT EXISTS invoice(
  id INTEGER PRIMARY KEY,
  appointment_id INTEGER NOT NULL,
  total INTEGER NOT NULL,
  FOREIGN KEY(appointment_id) REFERENCES appointment(id) ON DELETE CASCADE
);
"""

class SQLiteRepository(Repository):
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.conn.executescript(DDL)

    def begin(self): self.conn.execute("BEGIN")
    def commit(self): self.conn.commit()
    def rollback(self): self.conn.rollback()

    def get_client(self, client_id: int) -> Client:
        row = self.conn.execute("SELECT id,email FROM client WHERE id=?", (client_id,)).fetchone()
        if not row:
            raise KeyError("client not found")
        return Client(id=row[0], email=row[1])

    def create_appointment(self, a: Appointment) -> Appointment:
        cur = self.conn.execute(
            "INSERT INTO appointment(client_id,when_ts,notes) VALUES(?,?,?)",
            (a.client_id, a.when.isoformat(), a.notes),
        )
        a.id = cur.lastrowid
        return a

    def create_invoice(self, i: Invoice) -> Invoice:
        cur = self.conn.execute(
            "INSERT INTO invoice(appointment_id,total) VALUES(?,?)",
            (i.appointment_id, i.total),
        )
        i.id = cur.lastrowid
        return i

    def list_appointments(self) -> Iterable[Appointment]:
        rows = self.conn.execute("SELECT id,client_id,when_ts,notes FROM appointment").fetchall()
        from datetime import datetime
        return [
            Appointment(id=r[0], client_id=r[1], when=datetime.fromisoformat(r[2]), notes=r[3])
            for r in rows
        ]
