"""CSP Database Models - Popcorn and Homework Hacks.
MCQ: 5/5 (completed on the lesson page).
Each hack uses its own temporary database.
"""
import sqlite3

STATUSES = ("new", "handled")


def setup():
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE inquiries (
        id INTEGER PRIMARY KEY,
        form TEXT NOT NULL,
        email TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'new'
    )""")
    return db


def popcorn():
    print("\nPopcorn Hack")
    db = setup()

    class Inquiry:
        def __init__(self, form, email):
            self.form = form
            self.email = email
            self.status = "new"
            self.id = None

        def create(self):
            cursor = db.execute("INSERT INTO inquiries (form, email) VALUES (?, ?)",
                                (self.form, self.email))
            db.commit()
            self.id = cursor.lastrowid
            return self

        # leaving the starter code as it is for this hack
        def update_status(self, status):
            self.status = status
            return self

    # prediction: the object will say handled but the table will still say new
    # the code changes the status of the object but doesnt actually save it to the database
    ada = Inquiry("contact", "ada@example.com").create()
    ada.update_status("handled")
    print("object says:", ada.status)
    print("table says:", db.execute("SELECT status FROM inquiries WHERE id = ?",
                                    (ada.id,)).fetchone()[0])
    db.close()


def homework1():
    print("\nHomework Hack 1: Update")
    db = setup()

    class Inquiry:
        def __init__(self, form, email):
            self.id = None
            self.form = form
            self.email = email
            self.status = "new"

        def create(self):
            cursor = db.execute("INSERT INTO inquiries (form, email) VALUES (?, ?)",
                                (self.form, self.email))
            db.commit()
            self.id = cursor.lastrowid
            return self

        # check if the status is valid first, then update it and commit
        def update_status(self, status):
            if status not in STATUSES:
                raise ValueError("Invalid status")
            db.execute("UPDATE inquiries SET status = ? WHERE id = ?", (status, self.id))
            db.commit()
            self.status = status
            return self

    def stored_status(inquiry):
        return db.execute("SELECT status FROM inquiries WHERE id = ?", (inquiry.id,)).fetchone()[0]

    ada = Inquiry("contact", "ada@example.com").create()
    lin = Inquiry("newsletter", "lin@example.com").create()
    returned = ada.update_status("handled")
    checks = [
        ("Returns original object", returned is ada),
        ("Object updated", ada.status == "handled"),
        ("Database updated", stored_status(ada) == "handled"),
        ("Other row unchanged", stored_status(lin) == "new"),
    ]
    try:
        lin.update_status("deleted")
        rejected = False
    except ValueError:
        rejected = True
    checks += [("Invalid status rejected", rejected),
               ("Rejected update leaves object unchanged", lin.status == "new"),
               ("Rejected update leaves row unchanged", stored_status(lin) == "new")]
    report(checks)
    db.close()


def homework2():
    print("\nHomework Hack 2: Read")
    db = setup()
    rows = [("contact", "ada@example.com", "new"),
            ("newsletter", "lin@example.com", "new"),
            ("contact", "sam@example.com", "handled"),
            ("survey", "kai@example.com", "new")]
    db.executemany("INSERT INTO inquiries (form, email, status) VALUES (?, ?, ?)", rows)
    db.commit()

    class Inquiry:
        def __init__(self, form, email, status="new", id=None):
            self.id = id
            self.form = form
            self.email = email
            self.status = status

        @staticmethod
        def from_row(row):
            return Inquiry(form=row[1], email=row[2], status=row[3], id=row[0])

        @staticmethod
        def find(inquiry_id):
            row = db.execute("SELECT id, form, email, status FROM inquiries WHERE id = ?",
                             (inquiry_id,)).fetchone()
            if row is None:
                return None
            return Inquiry.from_row(row)

        @staticmethod
        def all_by(form=None, status=None):
            sql = "SELECT id, form, email, status FROM inquiries"
            conditions = []
            values = []
            if form is not None:
                conditions.append("form = ?")
                values.append(form)
            if status is not None:
                conditions.append("status = ?")
                values.append(status)
            if conditions:
                sql += " WHERE " + " AND ".join(conditions)
            sql += " ORDER BY id DESC"
            rows = db.execute(sql, values).fetchall()
            return [Inquiry.from_row(row) for row in rows]

    found = Inquiry.find(3)
    all_rows = Inquiry.all_by()
    report([
        ("Find returns an Inquiry", isinstance(found, Inquiry)),
        ("ID 3 has correct email", found is not None and found.email == "sam@example.com"),
        ("Missing ID returns None", Inquiry.find(99) is None),
        ("Read all four rows", len(all_rows) == 4),
        ("Newest first", [i.id for i in all_rows] == [4, 3, 2, 1]),
        ("Filter by form", [i.id for i in Inquiry.all_by(form="contact")] == [3, 1]),
        ("Filter by form and status", [i.id for i in Inquiry.all_by(form="contact", status="new")] == [1]),
    ])
    db.close()


def homework3():
    print("\nHomework Hack 3: Create and delete")
    db = setup()

    class Inquiry:
        def __init__(self, form, email):
            self.id = None
            self.form = form
            self.email = email
            self.status = "new"

        def create(self):
            try:
                cursor = db.execute("INSERT INTO inquiries (form, email) VALUES (?, ?)",
                                    (self.form, self.email))
                db.commit()
                self.id = cursor.lastrowid
                return self
            except sqlite3.IntegrityError:
                db.rollback()
                return None

        def delete(self):
            cursor = db.execute("DELETE FROM inquiries WHERE id = ?", (self.id,))
            db.commit()
            return cursor.rowcount > 0

    def count():
        return db.execute("SELECT COUNT(*) FROM inquiries").fetchone()[0]

    ada = Inquiry("contact", "ada@example.com").create()
    lin = Inquiry("newsletter", "lin@example.com").create()
    try:
        blank = Inquiry("contact", None).create()
        crashed = False
    except sqlite3.IntegrityError:
        blank = "crashed"
        crashed = True
    report([
        ("Missing email does not crash", not crashed),
        ("Invalid create returns None", blank is None),
        ("Two rows remain", count() == 2),
        ("Delete existing row returns True", ada.delete() is True),
        ("One row remains", count() == 1),
        ("Second delete returns False", ada.delete() is False),
    ])
    db.close()


def report(checks):
    for name, passed in checks:
        print(("PASS: " if passed else "FAIL: ") + name)
    print(f"---- {sum(passed for _, passed in checks)} / {len(checks)} passed ----")


if __name__ == "__main__":
    popcorn()
    homework1()
    homework2()
    homework3()
