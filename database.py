from datetime import date, datetime

import os
import psycopg
from psycopg.rows import dict_row


def get_connection():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row, prepare_threshold=None)


def create_spending(user_id: int, description: str, category: str, value: str, date: datetime):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO spendings (user_id, description, category, value, date) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING spending_id",
            (user_id, description, category, value, date),
        )
        return cursor.fetchone()["spending_id"]


def get_spendings(
        user_id: int,
        start_date: date | None = None,
        end_date: date | None = None,
        category: str | None = None,
    ):

    with get_connection() as conn:
        
        conditions = ["user_id = %s"]
        values = [user_id]

        if category is not None:
            conditions.append("category = %s")
            values.append(category)

        if start_date is not None:
            conditions.append("(date AT TIME ZONE 'America/Sao_Paulo')::date >= %s")
            values.append(start_date)

        if end_date is not None:
            conditions.append("(date AT TIME ZONE 'America/Sao_Paulo')::date <= %s")
            values.append(end_date)
        query = "SELECT * FROM spendings WHERE " + " AND ".join(conditions)

        cursor = conn.execute(query, values)
        
        return cursor.fetchall()


def get_spending_by_id(spending_id, user_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM spendings WHERE spending_id = %s AND user_id = %s",
            (spending_id, user_id),
        )
        return cursor.fetchone()


def update_spending(
    spending_id: int, user_id: int, description: str, category: str, value: str, date: datetime
):
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE spendings SET description = %s, category = %s, value = %s, date = %s WHERE spending_id = %s AND user_id = %s",
            (description, category, value, date, spending_id, user_id),
        )
        return cursor.rowcount


def delete_spending(spending_id: int, user_id: int):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM spendings WHERE spending_id = %s AND user_id = %s",
            (spending_id, user_id),
        )
        return cursor.rowcount


def get_month_spendings(year: int, month: int, user_id: int):
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT COALESCE(SUM(value), 0) AS total "
            "FROM spendings "
            "WHERE EXTRACT(YEAR FROM date AT TIME ZONE 'America/Sao_Paulo') = %s "
            "AND EXTRACT(MONTH FROM date AT TIME ZONE 'America/Sao_Paulo') = %s "
            "AND user_id = %s",
            (year, month, user_id),
        )
        row = cursor.fetchone()
        return row["total"]


def create_user(username, password_hash):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s) RETURNING user_id",
            (username, password_hash),
        )
        return cursor.fetchone()["user_id"]


def get_user_by_username(username):
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM users WHERE username = %s",
            (username,),
        )
        return cursor.fetchone()


def count_failed_logins(username: str, minutes: int):
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT COUNT(*) AS total FROM login_attempts "
            "WHERE username = %s AND attempted_at >= NOW() - make_interval(mins => %s)",
            (username, minutes),
        )
        return cursor.fetchone()["total"]


def register_failed_login(username: str):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM login_attempts WHERE attempted_at < NOW() - interval '1 day'"
        )
        conn.execute(
            "INSERT INTO login_attempts (username) VALUES (%s)",
            (username,),
        )


def clear_failed_login(username: str):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM login_attempts WHERE username = %s",
            (username,),
        )