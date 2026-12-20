from pathlib import Path
import sqlite3
from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
DB = Path(__file__).with_name("caretrack.db")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS customers(
          id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
          company TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS tickets(
          id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
          subject TEXT NOT NULL, description TEXT DEFAULT '', priority TEXT DEFAULT 'Medium',
          status TEXT DEFAULT 'Open', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS notes(
          id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
          body TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
        if con.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            con.executemany("INSERT INTO customers(name,email,company) VALUES(?,?,?)", [
              ("Aarav Sharma","aarav@example.com","Northstar Labs"),
              ("Maya Iyer","maya@example.com","BrightPath"),
              ("Rohan Das","rohan@example.com","CloudPeak")])
            con.executemany("INSERT INTO tickets(customer_id,subject,description,priority,status) VALUES(?,?,?,?,?)", [
              (1,"Unable to access dashboard","Login loop reported.","High","Open"),
              (2,"Billing clarification","Invoice question.","Medium","In Progress"),
              (3,"Export request","Monthly activity export help.","Low","Resolved")])

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/api/summary")
def summary():
    with db() as con:
        count = lambda q: con.execute(q).fetchone()[0]
        return jsonify(customers=count("SELECT COUNT(*) FROM customers"),
          total_tickets=count("SELECT COUNT(*) FROM tickets"),
          open_tickets=count("SELECT COUNT(*) FROM tickets WHERE status='Open'"),
          in_progress=count("SELECT COUNT(*) FROM tickets WHERE status='In Progress'"),
          resolved=count("SELECT COUNT(*) FROM tickets WHERE status='Resolved'"))

@app.get("/api/customers")
def customers():
    with db() as con:
        rows=con.execute("""SELECT c.*,COUNT(t.id) ticket_count FROM customers c
          LEFT JOIN tickets t ON t.customer_id=c.id GROUP BY c.id ORDER BY c.name""").fetchall()
        return jsonify([dict(x) for x in rows])

@app.post("/api/customers")
def create_customer():
    d=request.get_json(silent=True) or {}
    name=str(d.get("name","")).strip(); email=str(d.get("email","")).strip()
    if not name or "@" not in email: return jsonify(error="Enter a name and valid email."),400
    with db() as con:
        cur=con.execute("INSERT INTO customers(name,email,company) VALUES(?,?,?)",
          (name,email,str(d.get("company","")).strip()))
        return jsonify(id=cur.lastrowid),201

@app.get("/api/tickets")
def tickets():
    with db() as con:
        rows=con.execute("""SELECT t.*,c.name customer_name,c.company FROM tickets t
          JOIN customers c ON c.id=t.customer_id ORDER BY t.id DESC""").fetchall()
        return jsonify([dict(x) for x in rows])

@app.post("/api/tickets")
def create_ticket():
    d=request.get_json(silent=True) or {}
    try: cid=int(d.get("customer_id"))
    except (TypeError,ValueError): return jsonify(error="Choose a customer."),400
    subject=str(d.get("subject","")).strip(); priority=d.get("priority","Medium")
    if not subject or priority not in ("Low","Medium","High","Urgent"):
        return jsonify(error="Enter a subject and valid priority."),400
    with db() as con:
        if not con.execute("SELECT id FROM customers WHERE id=?",(cid,)).fetchone():
            return jsonify(error="Customer not found."),404
        cur=con.execute("INSERT INTO tickets(customer_id,subject,description,priority) VALUES(?,?,?,?)",
          (cid,subject,str(d.get("description","")),priority))
        return jsonify(id=cur.lastrowid),201

@app.patch("/api/tickets/<int:tid>")
def update_ticket(tid):
    d=request.get_json(silent=True) or {}; status=d.get("status"); priority=d.get("priority")
    if status is not None and status not in ("Open","In Progress","Resolved"):
        return jsonify(error="Invalid status."),400
    if priority is not None and priority not in ("Low","Medium","High","Urgent"):
        return jsonify(error="Invalid priority."),400
    with db() as con:
        if not con.execute("SELECT id FROM tickets WHERE id=?",(tid,)).fetchone():
            return jsonify(error="Ticket not found."),404
        if status: con.execute("UPDATE tickets SET status=? WHERE id=?",(status,tid))
        if priority: con.execute("UPDATE tickets SET priority=? WHERE id=?",(priority,tid))
    return jsonify(message="Ticket updated.")

@app.post("/api/customers/<int:cid>/notes")
def add_note(cid):
    body=str((request.get_json(silent=True) or {}).get("body","")).strip()
    if not body: return jsonify(error="Note cannot be empty."),400
    with db() as con:
        if not con.execute("SELECT id FROM customers WHERE id=?",(cid,)).fetchone():
            return jsonify(error="Customer not found."),404
        cur=con.execute("INSERT INTO notes(customer_id,body) VALUES(?,?)",(cid,body))
        return jsonify(id=cur.lastrowid),201

@app.get("/api/customers/<int:cid>/notes")
def get_notes(cid):
    with db() as con:
        rows=con.execute("SELECT * FROM notes WHERE customer_id=? ORDER BY id DESC",(cid,)).fetchall()
        return jsonify([dict(x) for x in rows])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
