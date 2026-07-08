"""Central configuration loader for the Travel Planner Agent."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # IBM watsonx.ai / Granite
    WATSONX_API_KEY = os.getenv("WATSONX_API_KEY", "")
    WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "")
    WATSONX_URL = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    WATSONX_MODEL_ID = os.getenv("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct")

    # Optional external data providers
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    MAPS_API_KEY = os.getenv("MAPS_API_KEY", "")

    # Demo mode: True if no watsonx credentials are configured, or explicitly set
    DEMO_MODE = (
        os.getenv("DEMO_MODE", "true").lower() == "true"
        or not (WATSONX_API_KEY and WATSONX_PROJECT_ID)
    )


config = Config()
