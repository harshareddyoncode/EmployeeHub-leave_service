import pika
import json
import os
from dotenv import load_dotenv

load_dotenv()

RABBITMQ_URL = os.getenv("RABBITMQ_URL")


def process_message(ch, method, properties, body):

    message = json.loads(body)

    print("Received event:", message)

    employee = message["employee"]

    print(
        f"Notification: Leave application received "
        f"from {employee['employee_name']}"
    )

    # Acknowledge successful processing
    ch.basic_ack(delivery_tag=method.delivery_tag)


def start_consumer():

    params = pika.URLParameters(RABBITMQ_URL)
    connection = pika.BlockingConnection(params)

    channel = connection.channel()

    channel.queue_declare(
        queue="leave_applied_queue",
        durable=True
    )

    channel.basic_consume(
        queue="leave_applied_queue",
        on_message_callback=process_message
    )

    print("Notification Service is waiting for messages...")

    channel.start_consuming()


if __name__ == "__main__":
    start_consumer()
    