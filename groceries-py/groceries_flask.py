import sqlite3
import re
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, jsonify, request

app = Flask(__name__)

NAME_MAX_LEN = 50

READ_ALL, READ_EXACT, READ_PATT = range(3)

COL_NUM, COL_NAME, COL_BRAND, COL_COST, COL_QTY, COL_SHOP, COL_LOC, COL_LAST_UPD = range(8)

#def ColToStr(type: int) -> str:
#    match type:
#        case COL_NAME:
#            return "name"
#        case COL_BRAND:
#            return "brand"
#        case COL_COST:
#            return "cost"
#        case COL_QTY:
#            return "qty"
#        case COL_SHOP:
#            return "shop"
#        case COL_LOC:
#            return "location"
#        case COL_LAST_UPD:
#            return "last_upd"
#        case _:
#            return "unknown"
#

class DbException(Exception):
    def __init__(self, msg, httpError) -> None:
        super().__init__()
        self.message = msg
        self.httpError = httpError

    def __str__(self) -> str:
        return self.message


def Errorify(msg: str) -> str:
    return jsonify({'Error': msg})


def Itemify(data: list) -> str:
    ret = {'Items': data}
    return jsonify(ret)


def ReadDBSqlite(type: int, query=None) -> list:
    try:
        with sqlite3.connect('groceries.db') as conn:
            if (type is READ_ALL):
                cursor = conn.execute("SELECT * from ItemsTable")
            elif (type is READ_PATT or type is READ_EXACT):
                if query is None:
                    raise ValueError('query is empty')
                if type == READ_PATT:
                    cursor = conn.execute(
                        "SELECT * FROM ItemsTable WHERE name LIKE ?", (f'%{query}%',))
                else:
                    cursor = conn.execute(
                        "SELECT * FROM ItemsTable WHERE name IS ?", (query,))
            else:
                raise RuntimeError(f'Unhandled read type {type}')

            rows = cursor.fetchall()
            return rows

    except Exception as e:
        raise DbException(f'{str(e)}', 500)

def UpdateDBSqlite(num, cost) -> None:
    try:
        with sqlite3.connect('groceries.db') as conn:
            conn.execute("UPDATE ItemsTable SET value=? WHERE num=?", (cost, num))
            conn.commit()
    except Exception as e:
        raise DbException(f'{str(e)}', 500)

def WriteDBSqlite(name, brand, cost, qty, shop, location, last_upd) -> None:
    try:
        with sqlite3.connect('groceries.db') as conn:
            conn.execute("INSERT INTO ItemsTable (name, brand, cost, quantity, shop, location, last_upd) VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (name, brand, cost, qty, shop, location, last_upd))
            conn.commit()
    except Exception as e:
        raise DbException(f'{str(e)}', 500)

#@app.route('/GetAll')
def GetAll():
    try:
        rows = ReadDBSqlite(READ_ALL)
    except DbException as e:
        return Errorify(e.message), e.httpError

    data = []
    for row in rows:
        normalized_qty = row[COL_QTY]/1000 if row[COL_QTY] > 25 else row[COL_QTY]
        c_q = row[COL_COST]/normalized_qty
        data.append({
            'num': row[COL_NUM],
            'name': row[COL_NAME],
            'brand': row[COL_BRAND],
            'cost': row[COL_COST],
            'qty': row[COL_QTY],
            'shop': row[COL_SHOP],
            'location': row[COL_LOC],
            'cost_qty': round(c_q, 2),
            'last_upd': row[COL_LAST_UPD]
        })
    # print(f"name = {row[1]}, cost = {row[2]}, shop = {row[3]}, location = {row[4]}")

    # Return JSON response
    return Itemify(data)


@app.route('/GetItems')
def GetItems():
    name = request.args.get('name')

    if not name:
        return GetAll()

    name.lower()
    rows = []
    try:
        rows = ReadDBSqlite(READ_PATT, name)
    except DbException as e:
        return Errorify(e.message, e.httpError)

    if len(rows) == 0:
        return Errorify('No such items found'), 400
    data = []
    for row in rows:
        normalized_qty = row[COL_QTY]/1000 if row[COL_QTY] > 25 else row[COL_QTY]
        c_q = row[COL_COST]/normalized_qty
        data.append({
            'num': row[COL_NUM],
            'name': row[COL_NAME],
            'brand': row[COL_BRAND],
            'cost': row[COL_COST],
            'qty': row[COL_QTY],
            'shop': row[COL_SHOP],
            'location': row[COL_LOC],
            'cost_qty': round(c_q, 2),
            'last_upd': row[COL_LAST_UPD]
        })
        # print(f"name = {row[1]}, cost = {row[2]}, shop = {row[3]}, location = {row[4]}")

    # Return JSON response
    return Itemify(data)


@app.route('/GetItemByNum')
def GetItemByNum():
    num_str = request.args.get('num')
    if not num_str:
        return Errorify("num parameter missing"), 400
    try:
        num_val = int(num_str)
    except:
        return Errorify("Invalid num"), 400
    try:
        with sqlite3.connect('groceries.db') as conn:
            cursor = conn.execute("SELECT * FROM ItemsTable WHERE num=?", (num_val,))
            row = cursor.fetchone()
            if not row:
                return Errorify(f"No item with num={num_val}"), 404
            return jsonify({
                'num': row[COL_NUM],
                'name': row[COL_NAME],
                'brand': row[COL_BRAND],
                'cost': row[COL_COST],
                'qty': row[COL_QTY],
                'shop': row[COL_SHOP],
                'location': row[COL_LOC],
                'last_upd': row[COL_LAST_UPD]
            })
    except Exception as e:
        return Errorify(str(e)), 500


@app.route('/AddNewItem', methods=['POST'])
def SetItem():
    if request.headers.get('Content-Type') != "application/json":
        return Errorify("Expecting json input"), 400
    try:
        data = request.json
    except:
        return Errorify("Invalid json request"), 400

    # Save the values
    name = data.get('name').lower().strip()
    brand = data.get('brand').lower().strip()
    cost = data.get('cost').strip()
    qty = data.get('qty').strip()
    shop = data.get('shop').lower().strip()
    location = data.get('location').lower().strip()
    last_upd = data.get('last_upd').strip()

    if not all([name, brand, cost, qty, shop, location, last_upd]):
        ret_err = Errorify(f'Missing {name} {brand} {cost} {qty} {shop} {location} {last_upd}'), 400
        return ret_err

    try:
        cost = float(cost)
        qty = int(qty)
        if cost <= 0 or qty <= 0:
            raise ValueError
        date_result = re.match(r"(\d{4})-(\d{2})-(\d{2})", last_upd)
        if not bool(date_result):
            raise ValueError
        last_upd=f"{date_result.group(3)}/{date_result.group(2)}/{date_result.group(1)}"
    except:
        return Errorify('cost, qty or date is not a valid value'), 400
    if len(name) > NAME_MAX_LEN:
        name = name[:NAME_MAX_LEN] + '..'
    name = name.lower()
    shop = shop.lower()
    location = location.lower()
    brand = brand.lower()

    # First search if item already present
    try:
        existing = ReadDBSqlite(READ_EXACT, name)
        if len(existing) != 0:
            for e_item in existing:
                print(f"{e_item}")
                e_name = e_item[COL_NAME]
                e_brand = e_item[COL_BRAND]
                e_qty = e_item[COL_QTY]
                e_shop = e_item[COL_SHOP]
                e_location = e_item[COL_LOC]
                # Check if location, shop and quantity are same
                if e_name == name and e_brand == brand and e_qty == qty and e_shop == shop and e_location == location:
                    return Errorify(f"Item '{name}' '{brand}' '{qty}' in '{shop}', '{location}' already exists"), 409

        # Insert into DB
        WriteDBSqlite(name, brand, cost, qty, shop, location, last_upd)
        #print(f'{name} {cost} {qty} {shop} {location} {last_upd}')

        return Errorify('None')
    except DbException as e:
        return Errorify(e.message), e.httpError
    except Exception as e:
        return Errorify(e.message), 500

def UpdateDBSqlite(num, cost, last_upd) -> None:
    try:
        with sqlite3.connect('groceries.db') as conn:
            conn.execute("UPDATE ItemsTable SET cost=?, last_upd=? WHERE num=?", 
                       (cost, last_upd, num))
            conn.commit()
    except Exception as e:
        raise DbException(f'{str(e)}', 500)

@app.route('/UpdateItem', methods=['POST'])
def UpdateItem():
    # Save the values
    num = request.form.get('num')
    cost = request.form.get('cost')
    last_upd = request.form.get('last_upd')

    if not all([num, cost, last_upd]):
        return Errorify('Missing params'), 400

    try:
        num = int(num)
        cost = float(cost)
        if cost <= 0:
            raise ValueError
        # Convert YYYY-MM-DD to DD/MM/YYYY
        date_result = re.match(r"(\d{4})-(\d{2})-(\d{2})", last_upd)
        if not bool(date_result):
            raise ValueError
        last_upd = f"{date_result.group(3)}/{date_result.group(2)}/{date_result.group(1)}"
    except:
        return Errorify('Invalid num, cost or date format'), 400

    try:
        with sqlite3.connect('groceries.db') as conn:
            cursor = conn.execute("SELECT * FROM ItemsTable WHERE num=?", (num,))
            row = cursor.fetchone()
            if not row:
                return Errorify(f'Item with num {num} not found'), 404
            
            if row[COL_COST] == cost and row[COL_LAST_UPD] == last_upd:
                return Errorify(f"No change in cost for item {num}"), 409

            UpdateDBSqlite(num, cost, last_upd)
            return Errorify('None')
    except DbException as e:
        return Errorify(e.message), e.httpError
    except Exception as e:
        return Errorify(str(e)), 500

def CreateTable() -> None:
    # Check for table. If doesnt exist, create
    with sqlite3.connect('groceries.db') as conn:
        conn.execute('''CREATE TABLE ItemsTable
             (num INTEGER NOT NULL,
             name TEXT NOT NULL,
             value REAL NOT NULL,
             quantity INTEGER NOT NULL,
             shop TEXT NOT NULL,
             location TEXT NOT NULL,
             last_upd TEXT NOT NULL,
             PRIMARY KEY("num");''')

        conn.commit()


if __name__ == '__main__':
    log_file = 'grocer_py.log'
    handler = RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=3
    )
    handler.setLevel(logging.DEBUG)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.DEBUG)
    app.run()

