from typing import Protocol


# --- 1. Target Interface (Do not change) ---
class DatabaseClient(Protocol):
    def query(self, target: str) -> list[str]:
        """Returns a clean list of user names."""
        ...


# --- 2. Incompatible Third-Party Drivers (Do not change) ---
class PostgresDriver:
    def execute_sql(self, sql: str) -> list[tuple]:
        print(f"[Postgres] Running: {sql}")
        return [("Alice",), ("Bob",)]


class MongoDriver:
    def find_documents(self, collection: str) -> list[dict]:
        print(f"[Mongo] Searching collection: {collection}")
        return [{"name": "Charlie"}, {"name": "Diana"}]


# --- 3. TODO: Write Your Two Adapters Here ---
class PostgresAdapter:
    def __init__(self, driver: PostgresDriver):
        self.driver = driver

    def query(self, sql:str):
        results =  self.driver.execute_sql(sql)
        return [row[0] for row in results]


class MongoAdapter:
    def __init__(self, driver: MongoDriver):
        self.driver = driver

    def query(self, collection:str):
        documents = self.driver.find_documents(collection)
        return [doc['name'] for doc in documents]


# --- 4. Client Code (Do not change) ---
def run_report(db: DatabaseClient, target: str) -> None:
    results = db.query(target)
    print("Report Results:", results)


# --- 5. Test Your Solution ---
if __name__ == "__main__":
    pg_driver = PostgresDriver()
    mongo_driver = MongoDriver()


    # Wrap the drivers in your adapters and pass them to run_report:
    run_report(PostgresAdapter(pg_driver), "SELECT name FROM users")
    run_report(MongoAdapter(mongo_driver), "users")
