import pika
from rabbitmq_config import RABBITMQ_URL

def get_rabbitmq_connection():
    params = pika.URLParameters(RABBITMQ_URL)
    connection = pika.BlockingConnection(params)
    return connection


