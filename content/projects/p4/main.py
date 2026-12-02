import os, sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB = os.environ.get("DB_PATH", "shop.db")
app = FastAPI(title="Shop API")


def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.executescript("""CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT, price REAL, stock INTEGER);
    CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, total REAL, status TEXT DEFAULT 'pending');
    CREATE TABLE IF NOT EXISTS order_items(order_id INTEGER, product_id INTEGER, qty INTEGER, price REAL);""")
    return c


class ProductIn(BaseModel):
    name: str
    price: float
    stock: int


class Line(BaseModel):
    product_id: int
    qty: int


class OrderIn(BaseModel):
    items: list[Line]


@app.post("/products", status_code=201)
def add_product(p: ProductIn):
    if p.price <= 0 or p.stock < 0:
        raise HTTPException(422, "invalid_product")
    with db() as c:
        cur = c.execute("INSERT INTO products(name,price,stock) VALUES(?,?,?)", (p.name, p.price, p.stock))
        return {"id": cur.lastrowid, **p.model_dump()}


@app.get("/products")
def products():
    with db() as c:
        return [dict(r) for r in c.execute("SELECT * FROM products")]


@app.post("/orders", status_code=201)
def order(o: OrderIn):
    if not o.items:
        raise HTTPException(422, "empty_order")
    c = db()
    try:
        total = 0.0
        prepared = []
        for line in o.items:
            p = c.execute("SELECT * FROM products WHERE id=?", (line.product_id,)).fetchone()
            if not p:
                raise HTTPException(404, f"product_{line.product_id}_not_found")
            if line.qty < 1 or line.qty > p["stock"]:
                raise HTTPException(409, f"insufficient_stock_{p['id']}")
            total += p["price"] * line.qty          # السعر من القاعدة وليس من العميل
            prepared.append((p["id"], line.qty, p["price"]))
        cur = c.execute("INSERT INTO orders(total) VALUES(?)", (total,))
        for pid, qty, price in prepared:
            c.execute("INSERT INTO order_items VALUES(?,?,?,?)", (cur.lastrowid, pid, qty, price))
            c.execute("UPDATE products SET stock = stock - ? WHERE id=?", (qty, pid))
        c.commit()
        return {"id": cur.lastrowid, "total": total, "status": "pending"}
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()


@app.post("/orders/{oid}/pay")
def pay(oid: int):
    with db() as c:
        if c.execute("UPDATE orders SET status='paid' WHERE id=? AND status='pending'", (oid,)).rowcount == 0:
            raise HTTPException(404, "not_found_or_not_pending")
        return {"id": oid, "status": "paid"}
