import sqlite3
import threading
import time

from app.sample_data import seed_database


class DatabaseManager:
    def __init__(self):
        self._lock = threading.Lock()
        self._conn: sqlite3.Connection | None = None

    def get_connection(self) -> sqlite3.Connection:
        if self._conn is None:
            self.reset()
        return self._conn

    def reset(self):
        with self._lock:
            if self._conn:
                self._conn.close()
            self._conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
            seed_database(self._conn)

    def execute(self, sql: str) -> dict:
        """Execute SQL and return results. DML is wrapped in savepoint and rolled back."""
        conn = self.get_connection()
        sql_stripped = sql.strip().rstrip(";").strip()
        first_word = sql_stripped.split()[0].upper() if sql_stripped else ""
        is_dml = first_word in ("INSERT", "UPDATE", "DELETE")

        start = time.perf_counter()
        try:
            with self._lock:
                if is_dml:
                    conn.execute("SAVEPOINT exercise_run")
                    try:
                        cursor = conn.execute(sql)
                        affected = cursor.rowcount
                        elapsed = (time.perf_counter() - start) * 1000
                        return {
                            "columns": [],
                            "rows": [],
                            "affected": affected,
                            "time_ms": round(elapsed, 2),
                        }
                    finally:
                        conn.execute("ROLLBACK TO exercise_run")
                        conn.execute("RELEASE exercise_run")
                else:
                    cursor = conn.execute(sql)
                    columns = [desc[0] for desc in cursor.description] if cursor.description else []
                    rows = [list(row) for row in cursor.fetchall()]
                    elapsed = (time.perf_counter() - start) * 1000
                    return {
                        "columns": columns,
                        "rows": rows,
                        "time_ms": round(elapsed, 2),
                    }
        except sqlite3.Error as e:
            return {"error": str(e)}

    def execute_for_validation(self, user_sql: str, solution_sql: str, mode: str, verify_query: str | None = None) -> dict:
        """Run both user and solution SQL, return comparison results."""
        conn = self.get_connection()

        with self._lock:
            # Run solution
            try:
                if mode == "dml":
                    conn.execute("SAVEPOINT sol_run")
                    try:
                        conn.execute(solution_sql)
                        sol_cursor = conn.execute(verify_query)
                        sol_cols = [d[0] for d in sol_cursor.description] if sol_cursor.description else []
                        sol_rows = [list(r) for r in sol_cursor.fetchall()]
                    finally:
                        conn.execute("ROLLBACK TO sol_run")
                        conn.execute("RELEASE sol_run")
                else:
                    sol_cursor = conn.execute(solution_sql)
                    sol_cols = [d[0] for d in sol_cursor.description] if sol_cursor.description else []
                    sol_rows = [list(r) for r in sol_cursor.fetchall()]
            except sqlite3.Error as e:
                return {"error": f"Solution error (report bug): {e}"}

            # Run user query
            try:
                if mode == "dml":
                    conn.execute("SAVEPOINT usr_run")
                    try:
                        conn.execute(user_sql)
                        usr_cursor = conn.execute(verify_query)
                        usr_cols = [d[0] for d in usr_cursor.description] if usr_cursor.description else []
                        usr_rows = [list(r) for r in usr_cursor.fetchall()]
                    finally:
                        conn.execute("ROLLBACK TO usr_run")
                        conn.execute("RELEASE usr_run")
                else:
                    usr_cursor = conn.execute(user_sql)
                    usr_cols = [d[0] for d in usr_cursor.description] if usr_cursor.description else []
                    usr_rows = [list(r) for r in usr_cursor.fetchall()]
            except sqlite3.Error as e:
                return {"error": str(e), "correct": False}

        # Compare
        if mode == "exact":
            correct = usr_cols == sol_cols and usr_rows == sol_rows
        elif mode == "ordered":
            correct = usr_rows == sol_rows
        elif mode == "dml":
            correct = sorted([str(r) for r in usr_rows]) == sorted([str(r) for r in sol_rows])
        else:  # unordered
            correct = sorted([str(r) for r in usr_rows]) == sorted([str(r) for r in sol_rows])

        result = {
            "correct": correct,
            "actual_columns": usr_cols,
            "actual_rows": usr_rows,
            "expected_row_count": len(sol_rows),
            "actual_row_count": len(usr_rows),
        }
        if not correct:
            result["expected_columns"] = sol_cols
            if len(sol_rows) <= 20:
                result["expected_rows"] = sol_rows
        return result

    def get_schema(self) -> list[dict]:
        conn = self.get_connection()
        cursor = conn.execute("SELECT name, sql FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = []
        for row in cursor.fetchall():
            col_cursor = conn.execute(f"PRAGMA table_info('{row[0]}')")
            columns = [
                {"name": c[1], "type": c[2], "notnull": bool(c[3]), "pk": bool(c[5])}
                for c in col_cursor.fetchall()
            ]
            tables.append({"name": row[0], "sql": row[1], "columns": columns})
        return tables


db = DatabaseManager()
