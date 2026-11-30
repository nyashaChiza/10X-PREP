from functools import lru_cache
from time import time,sleep

def connect_to_database(user:str, password:str, port:int):
    # Simulate a database connection
    return {'status': 'connected', 'timestamp': time()}

class Database:

    _connection:dict = {}

    def __init__(self, user:str, passowrd:str, port:int):
        self.user = user
        self.password = passowrd
        self.port = port

    def get_connection(self):
        Database._connection = connect_to_database(self.user, self.password, self.port)
        return Database._connection

    @classmethod
    def close_connection(cls):
        cls._connection.clear()
        get_database_connection.cache_clear()


@lru_cache(maxsize=1)
def get_database_connection(user:str, password:str, port:int):
    db = Database(user, password, port)
    return db.get_connection()

connection1 = get_database_connection('admin', '12345', '587')
connection2 = get_database_connection('admin', '12345', '587')

print(f"connection 1:{connection1.get('timestamp')}")
print(f"connection 2:{connection2.get('timestamp')}")

assert connection1 is connection2, "Connections are not the same instance"

Database.close_connection()
print(f"connection 2 closed:{connection2.get('timestamp')}")
