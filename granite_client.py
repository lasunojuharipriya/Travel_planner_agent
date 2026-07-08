"""
Wrapper around IBM watsonx.ai for calling the IBM Granite foundation model.

Requires an IBM Cloud Lite account with watsonx.ai access:
  - WATSONX_API_KEY   : IBM Cloud IAM API key
  - WATSONX_PROJECT_ID: watsonx.ai project ID
  - WATSONX_URL       : regional watsonx.ai endpoint
  - WATSONX_MODEL_ID  : e.g. "ibm/granite-3-8b-instruct"

If credentials are absent, `DEMO_MODE` kicks in and calls are routed to a local
canned-response generator so the app still runs for demo/evaluation purposes.
"""
import json
from config import config

try:
    from ibm_watsonx_ai import Credentials
    from ibm_watsonx_ai.foundation_models import ModelInference
    _WATSONX_SDK_AVAILABLE = True
except ImportError:
    _WATSONX_SDK_AVAILABLE = False


class GraniteClient:
    def __init__(self):
        self.demo_mode = config.DEMO_MODE or not _WATSONX_SDK_AVAILABLE
        self._model = None

        if not self.demo_mode:
            credentials = Credentials(
                url=config.WATSONX_URL,
                api_key=config.WATSONX_API_KEY,
            )
            self._model = ModelInference(
                model_id=config.WATSONX_MODEL_ID,
                credentials=credentials,
                project_id=config.WATSONX_PROJECT_ID,
                params={
                    "decoding_method": "greedy",
                    "max_new_tokens": 1200,
                    "repetition_penalty": 1.05,
                },
            )

    def generate(self, prompt: str, as_json: bool = False) -> str:
        """Send a prompt to Granite and return the raw text response."""
        if self.demo_mode:
            return self._demo_generate(prompt, as_json)

        response = self._model.generate_text(prompt=prompt)
        return response

    # ------------------------------------------------------------------ #
    # Demo / offline fallback so the repo runs without live IBM credentials
    # ------------------------------------------------------------------ #
    def _demo_generate(self, prompt: str, as_json: bool) -> str:
        if "Return ONLY valid JSON" in prompt and "preferences" in prompt.lower():
            return json.dumps({
                "destination": "Goa, India",
                "duration_days": 4,
                "budget_inr": 25000,
                "travelers": 2,
                "interests": ["beaches", "seafood", "nightlife"],
                "pace": "relaxed",
                "dietary": "no restrictions",
            })

        if "itinerary" in prompt.lower():
            return json.dumps({
                "destination": "Goa, India",
                "days": [
                    {
                        "day": 1,
                        "theme": "Arrival & North Goa beaches",
                        "activities": [
                            "Check-in at beach-side stay in Baga",
                            "Relax at Baga Beach",
                            "Sunset at Anjuna Beach + flea market",
                        ],
                        "meals": ["Local cafe breakfast", "Beach shack seafood dinner"],
                        "transport": "Airport pickup by taxi",
                        "est_cost_inr": 4500,
                    },
                    {
                        "day": 2,
                        "theme": "Water sports & Fort Aguada",
                        "activities": [
                            "Parasailing / jet-ski at Candolim",
                            "Visit Fort Aguada",
                            "Evening at Candolim beach",
                        ],
                        "meals": ["Hotel breakfast", "Goan thali lunch"],
                        "transport": "Scooter rental",
                        "est_cost_inr": 6000,
                    },
                ],
                "note": "Demo itinerary generated offline (no watsonx credentials found).",
            })

        return "Granite demo response: " + prompt[:200]


granite_client = GraniteClient()
