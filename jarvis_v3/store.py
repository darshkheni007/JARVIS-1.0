import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


IST = timezone(timedelta(hours=5, minutes=30))


@dataclass
class Contact:
    name: str
    phone: str


class Store:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init(self):
        with self._connect() as conn:
            conn.executescript(
                """
                create table if not exists settings (
                    key text primary key,
                    value text
                );
                create table if not exists contacts (
                    name text primary key,
                    phone text not null
                );
                create table if not exists notes (
                    id integer primary key autoincrement,
                    text text not null,
                    created_at text not null
                );
                create table if not exists tasks (
                    id integer primary key autoincrement,
                    text text not null,
                    done integer not null default 0,
                    created_at text not null
                );
                create table if not exists reminders (
                    id integer primary key autoincrement,
                    text text not null,
                    due_at text not null,
                    fired integer not null default 0
                );
                create table if not exists history (
                    id integer primary key autoincrement,
                    user text not null,
                    jarvis text not null,
                    created_at text not null
                );
                """
            )

        # Defaults
        self.set_setting_if_missing("language", "English")
        self.set_setting_if_missing("voice_rate", "235")
        self.set_setting_if_missing("log_enabled", "true")
        self.set_setting_if_missing("hotkey_enabled", "false")

    def wipe_all(self):
        with self._connect() as conn:
            conn.executescript(
                """
                delete from history;
                delete from contacts;
                delete from notes;
                delete from tasks;
                delete from reminders;
                delete from settings;
                """
            )
        self._init()

    def set_setting_if_missing(self, key: str, value: str):
        with self._connect() as conn:
            row = conn.execute("select value from settings where key = ?", (key,)).fetchone()
            if row is None:
                conn.execute("insert into settings(key, value) values (?, ?)", (key, value))

    def get_setting(self, key: str, default: str | None = None) -> str | None:
        with self._connect() as conn:
            row = conn.execute("select value from settings where key = ?", (key,)).fetchone()
            return (row["value"] if row else default)

    def set_setting(self, key: str, value: str):
        with self._connect() as conn:
            conn.execute("insert into settings(key, value) values(?, ?) on conflict(key) do update set value=excluded.value", (key, value))

    def add_history(self, user: str, jarvis: str):
        if (self.get_setting("log_enabled", "true") or "true").lower() != "true":
            return
        now = datetime.now(IST).isoformat()
        with self._connect() as conn:
            conn.execute("insert into history(user, jarvis, created_at) values(?, ?, ?)", (user, jarvis, now))
            # keep last 50
            conn.execute(
                "delete from history where id not in (select id from history order by id desc limit 50)"
            )

    def get_recent_history(self, limit: int = 5) -> str:
        with self._connect() as conn:
            rows = conn.execute("select user, jarvis from history order by id desc limit ?", (limit,)).fetchall()
        rows = list(reversed(rows))
        return "\n".join([f"User: {r['user']}\nJarvis: {r['jarvis']}" for r in rows])

    def save_contact(self, name: str, phone: str):
        name = normalize_name(name)
        with self._connect() as conn:
            conn.execute("insert into contacts(name, phone) values(?, ?) on conflict(name) do update set phone=excluded.phone", (name, phone))

    def get_contact_phone(self, name: str) -> str | None:
        name = normalize_name(name)
        with self._connect() as conn:
            row = conn.execute("select phone from contacts where name = ?", (name,)).fetchone()
            if row:
                return row["phone"]
            # fuzzy: substring
            row = conn.execute("select name, phone from contacts").fetchall()
        for r in row:
            if name in r["name"] or r["name"] in name:
                return r["phone"]
        return None

    def list_contacts(self) -> list[Contact]:
        with self._connect() as conn:
            rows = conn.execute("select name, phone from contacts order by name asc limit 20").fetchall()
        return [Contact(name=r["name"], phone=r["phone"]) for r in rows]


def normalize_name(name: str) -> str:
    import re

    name = name.lower().strip()
    name = re.sub(r"[^\w\s]", "", name)
    name = " ".join(name.split())
    return name

