import pandas as pd

TABLE = "records"


# This loads the CSV into the database
def load_csv(conn, csv_path):
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)


# This gets the column names
def get_columns(conn):
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")
    return [column[0] for column in cur.description]


# This displays all records
def get_all_records(conn):
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {TABLE}", conn)


# This counts all records
def count_records(conn):
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
    return cur.fetchone()[0]


# This checks if the column exists
def _check_column(conn, column):
    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")


# This searches for records
def search_records(conn, column, text):
    _check_column(conn, column)
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
    return pd.read_sql(sql, conn, params=(f"%{text}%",))


# This adds a new record
def add_record(conn, values):
    for column in values:
        _check_column(conn, column)

    names = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    cur = conn.cursor()
    cur.execute(f"INSERT INTO {TABLE} ({names}) VALUES ({marks})", tuple(values.values()))
    conn.commit()


# This updates an existing record
def update_record(conn, row_id, column, value):
    _check_column(conn, column)
    cur = conn.cursor()
    cur.execute(f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?", (value, row_id))
    conn.commit()
    return cur.rowcount


# This deletes a record
def delete_record(conn, row_id):
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount