import csv
import os
import sys
from contextlib import closing
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

DATA_DIR = Path(__file__).resolve().parent / "north_data"


def read_rows(filename, columns):
    path = DATA_DIR / filename
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or set(reader.fieldnames) != set(columns):
            raise ValueError(f"{filename}: неожиданные названия колонок.")

        rows = []
        for row in reader:
            if None in row or any(not row[column] for column in columns):
                raise ValueError(f"{filename}, строка {reader.line_num}: неполная запись.")
            rows.append(tuple(row[column] for column in columns))
    return rows


def load_data(connection):
    employees = read_rows(
        "employees_data.csv",
        ("employee_id", "first_name", "last_name", "title", "birth_date", "notes"),
    )
    customers = read_rows(
        "customers_data.csv", ("customer_id", "company_name", "contact_name")
    )
    orders = read_rows(
        "orders_data.csv", ("order_id", "customer_id", "employee_id", "order_date", "ship_city")
    )

    with connection, connection.cursor() as cursor:
        execute_values(cursor, """
            INSERT INTO employees (employee_id, first_name, last_name, title, birth_date, notes)
            VALUES %s
            ON CONFLICT (employee_id) DO UPDATE SET
                first_name = EXCLUDED.first_name,
                last_name = EXCLUDED.last_name,
                title = EXCLUDED.title,
                birth_date = EXCLUDED.birth_date,
                notes = EXCLUDED.notes
        """, employees)
        execute_values(cursor, """
            INSERT INTO customers (customer_id, company_name, contact_name)
            VALUES %s
            ON CONFLICT (customer_id) DO UPDATE SET
                company_name = EXCLUDED.company_name,
                contact_name = EXCLUDED.contact_name
        """, customers)
        execute_values(cursor, """
            INSERT INTO orders (order_id, customer_id, employee_id, order_date, ship_city)
            VALUES %s
            ON CONFLICT (order_id) DO UPDATE SET
                customer_id = EXCLUDED.customer_id,
                employee_id = EXCLUDED.employee_id,
                order_date = EXCLUDED.order_date,
                ship_city = EXCLUDED.ship_city
        """, orders)

    return len(employees), len(customers), len(orders)


def main():
    try:
        with closing(psycopg2.connect(
            dbname=os.getenv("PGDATABASE", "north"),
            host=os.getenv("PGHOST", "localhost"),
            user=os.getenv("PGUSER", "postgres"),
            connect_timeout=5,
        )) as connection:
            employees, customers, orders = load_data(connection)
    except (OSError, ValueError, csv.Error, psycopg2.Error) as error:
        print(f"Импорт не удался: {error}", file=sys.stderr)
        return 1

    print(f"Импорт завершён. Сотрудники: {employees}, клиенты: {customers}, заказы: {orders}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
