"""One fictional shop's last box. Only standard library modules required."""
import concurrent.futures
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

VERSION = "boxes-1"


def reserve(db, shop, box):
    conn = sqlite3.connect(db)
    try:
        with conn:
            changed = conn.execute(
                "UPDATE boxes SET stock=stock-1 WHERE shop=? AND id=? AND stock>0",
                (shop, box),
            ).rowcount
        return 201 if changed else 409
    finally:
        conn.close()


def smoke():
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "bakery.sqlite"
        conn = sqlite3.connect(db)
        conn.execute("CREATE TABLE boxes(shop TEXT, id INTEGER, stock INTEGER, PRIMARY KEY(shop,id))")
        conn.execute("INSERT INTO boxes VALUES ('Palermo',1,1)")
        conn.commit()
        conn.close()
        if reserve(db, "Another shop", 1) != 409:
            raise RuntimeError("Cross-shop reservation")
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            outcomes = sorted(pool.map(lambda _: reserve(db, "Palermo", 1), range(2)))
        if outcomes != [201, 409]:
            raise RuntimeError("The last box must have exactly one claimant")
        print(json.dumps({"reservations": outcomes, "tenant_isolation": True, "executed": 2, "failed": 0}))


if __name__ == "__main__":
    if sys.argv[1:] == ["version"]:
        print(VERSION)
    elif sys.argv[1:] == ["health"]:
        print("ready")
    elif sys.argv[1:] == ["smoke"]:
        smoke()
    else:
        sys.exit("Use version, health or smoke")
