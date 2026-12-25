"""Isolated SQLite exercise with synthetic values and no external connection."""

import sqlite3, json
from pathlib import Path
from contextlib import closing


def exercise():
    limit = json.loads(Path(__file__).with_name("entities.json").read_text(encoding="utf-8"))[
        "User.email"
    ]["rules"]["maxLength"]
    assert type(limit) == int and limit > 0
    with closing(sqlite3.connect(":memory:")) as db, closing(
        sqlite3.connect(":memory:")
    ) as restored:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute(
            f"CREATE TABLE users(user_id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE CHECK(length(email) <= {limit}))"
        )
        db.execute(
            "CREATE TABLE sessions(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE)"
        )
        sample = "a" * (limit - 13) + "@example.test"
        assert len(sample) == limit
        with db:
            db.execute("INSERT INTO users(email) VALUES (?)", (sample,))
        for bad in [sample, "a" + sample, None]:
            try:
                with db:
                    db.execute("INSERT INTO users(email) VALUES (?)", (bad,))
            except sqlite3.IntegrityError:
                continue
            raise AssertionError("invalid write accepted")
        try:
            with db:
                db.execute("INSERT INTO sessions VALUES(1,1)")
                db.execute("INSERT INTO sessions VALUES(2,2)")
        except sqlite3.IntegrityError:
            pass
        assert db.execute("SELECT count(*) FROM sessions").fetchone() == (0,)
        db.backup(restored)
        db.execute("BEGIN")
        db.execute("ALTER TABLE users ADD COLUMN active INTEGER DEFAULT 1")
        db.rollback()
        assert len(db.execute("PRAGMA table_info(users)").fetchall()) == 2
        with db:
            db.execute("ALTER TABLE users ADD COLUMN active INTEGER DEFAULT 1")
        assert db.execute("SELECT email,active FROM users").fetchone() == (sample, 1)
        assert restored.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert restored.execute("SELECT email FROM users").fetchall() == [(sample,)]
        assert len(restored.execute("PRAGMA table_info(users)").fetchall()) == 2
        return dict(
            engine=sqlite3.sqlite_version,
            maxLength=limit,
            accepted=limit,
            rejected=limit + 1,
            unique=True,
            notNull=True,
            rollback=True,
            migration=True,
            restore=True,
        )


if __name__ == "__main__":
    print(json.dumps(exercise()))
