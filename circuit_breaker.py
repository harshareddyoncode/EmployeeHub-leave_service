
import time


class CircuitBreaker:

    def __init__(self, failure_threshold=3, recovery_timeout=10):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self.failure_count = 0
        self.state = "CLOSED"
        self.last_failure_time = None

    def call(self, function, *args):

        if self.state == "OPEN":

            if time.time() - self.last_failure_time >= self.recovery_timeout:
                self.state = "HALF-OPEN"
                print("Circuit is HALF-OPEN")

            else:
                raise Exception("Circuit is OPEN. Request blocked.")

        try:
            result = function(*args)

            self.failure_count = 0
            self.state = "CLOSED"

            return result

        except Exception:
            self.failure_count += 1
            self.last_failure_time = time.time()

            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                print("Circuit is OPEN")

            raise
