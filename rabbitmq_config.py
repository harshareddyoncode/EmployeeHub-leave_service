import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

RABBITMQ_URL = os.getenv("RABBITMQ_URL")



