from time import time, sleep
from functools import wraps
import socket
import random



def rate_limiter(max_times:int =3, period:float = 5):
    def decorator(func):
        time_stamps = {}
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            time_stamp = int(time()-1796035014)
            hostname = socket.gethostname()
            ip_address = socket.gethostbyname(hostname)

            if time_stamps.get(ip_address) is None:
                time_stamps[ip_address] = [time_stamp]

            else:
                time_stamps[ip_address].append(time_stamp)

            print(time_stamps)

            for stamp in time_stamps[ip_address]:
                if  time_stamp - stamp > period:
                    time_stamps[ip_address].remove(stamp)
                
            if len(time_stamps[ip_address]) > max_times:
                raise RuntimeError("Rate limit exceeded")
            return func(*args, **kwargs)
        return wrapper
    return decorator

@rate_limiter(max_times=3, period=5)
def fetch_users():
    print("Fetching users...")


if __name__ == "__main__":
    for _ in range(25):
        try:    
            fetch_users()
            sleep(random.randint(1, 3))
        except RuntimeError as e:
            print('rate limit exceeded, waiting for 5 seconds...')
            sleep(5)
            fetch_users()