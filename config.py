import os
from dotenv import load_dotenv

load_dotenv(override=True)

OWM_API_KEY = os.getenv("OWM_API_KEY")