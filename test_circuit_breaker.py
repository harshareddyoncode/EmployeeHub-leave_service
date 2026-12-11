
import time

from circuit_breaker import CircuitBreaker


def employee_service():
    print("Calling EmployeeHub...")

    raise Exception("EmployeeHub is unavailable")


breaker = CircuitBreaker(
    failure_threshold=3,
    recovery_timeout=10
)

# Three failed requests
for i in range(3):
    try:
        breaker.call(employee_service)

    except Exception as error:
        print(f"Attempt {i + 1}: {error}")

print("Current state:", breaker.state)

# Try another request immediately
try:
    breaker.call(employee_service)

except Exception as error:
    print("Next request:", error)

print("Waiting 10 seconds...")
time.sleep(10)

# Try again after waiting
try:
    breaker.call(employee_service)

except Exception as error:
    print("Recovery test:", error)

print("Final state:", breaker.state)
