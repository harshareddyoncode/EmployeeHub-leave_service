import pika

import json
from rabbitmq_connection import get_rabbitmq_connection


def publish_leave_event(employee_data):

    connection = None

    try:
        connection = get_rabbitmq_connection()
        channel = connection.channel()

        channel.confirm_delivery()

        channel.queue_declare(
            queue="leave_applied_queue",
            durable=True
        )

        message = {
            "event": "LeaveApplied",
            "employee": employee_data
        }

        channel.basic_publish(
            exchange="",
            routing_key="leave_applied_queue",
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2
            )
        )

        return True

    except pika.exceptions.AMQPError as error:
        print(f"RabbitMQ publishing failed: {error}")
        return False

    finally:
        if connection and connection.is_open:
            connection.close()