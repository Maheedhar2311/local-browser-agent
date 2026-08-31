import os
import time
import requests


class OllamaClient:
    """
    Hosted LLM client used by the browser agent.

    The class keeps the name OllamaClient so the rest of the
    existing project does not need to be changed.

    It does NOT run Ollama locally.

    Environment variables:

    GROQ_API_KEY
        Your Groq API key.

    GROQ_MODEL
        Optional Groq model.
        Default: openai/gpt-oss-20b

    GROQ_API_URL
        Optional API URL.
    """

    def __init__(self, model: str = None):

        self.api_key = os.environ.get(
            "GROQ_API_KEY"
        )

        self.model = (
            model
            or os.environ.get(
                "GROQ_MODEL",
                "openai/gpt-oss-20b"
            )
        )

        self.api_url = os.environ.get(
            "GROQ_API_URL",
            "https://api.groq.com/openai/v1/chat/completions"
        )

        if not self.api_key:

            raise RuntimeError(
                "\n"
                "GROQ_API_KEY is not set.\n\n"
                "Set your Groq API key before running "
                "the browser agent.\n\n"
                "PowerShell example:\n"
                '$env:GROQ_API_KEY="your_api_key"\n'
            )

    # ==================================================
    # Generate
    # ==================================================

    def generate(
        self,
        prompt: str,
        max_tokens: int = 512
    ):

        if not prompt:

            raise ValueError(
                "Prompt cannot be empty."
            )

        headers = {
            "Authorization": (
                f"Bearer {self.api_key}"
            ),
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": max_tokens
        }

        last_error = None

        # Retry a few times because hosted APIs can
        # occasionally return an empty completion.
        for attempt in range(3):

            try:

                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=120
                )

            except requests.exceptions.ConnectionError as exc:

                last_error = (
                    f"Could not connect to Groq API: {exc}"
                )

                time.sleep(2)

                continue

            except requests.exceptions.Timeout:

                last_error = (
                    "Groq API request timed out."
                )

                time.sleep(2)

                continue

            except requests.exceptions.RequestException as exc:

                last_error = (
                    f"Groq API request failed: {exc}"
                )

                time.sleep(2)

                continue

            # ------------------------------------------
            # HTTP errors
            # ------------------------------------------

            if response.status_code != 200:

                try:

                    error_data = response.json()

                except Exception:

                    error_data = response.text

                raise RuntimeError(
                    "\n"
                    "Groq API returned an error.\n\n"
                    f"Model: {self.model}\n"
                    f"Status Code: {response.status_code}\n"
                    f"Response: {error_data}\n"
                )

            # ------------------------------------------
            # Parse response
            # ------------------------------------------

            try:

                data = response.json()

            except Exception as exc:

                last_error = (
                    f"Could not parse Groq response: {exc}"
                )

                time.sleep(1)

                continue

            # ------------------------------------------
            # Extract response safely
            # ------------------------------------------

            try:

                choices = data.get(
                    "choices",
                    []
                )

                if not choices:

                    last_error = (
                        "Groq returned no choices."
                    )

                    time.sleep(1)

                    continue

                message = choices[0].get(
                    "message",
                    {}
                )

                content = message.get(
                    "content"
                )

            except Exception as exc:

                last_error = (
                    f"Could not extract response: {exc}"
                )

                time.sleep(1)

                continue

            # ------------------------------------------
            # Validate content
            # ------------------------------------------

            if content and str(content).strip():

                return str(content).strip()

            last_error = (
                "Groq returned an empty response."
            )

            time.sleep(1)

        raise RuntimeError(
            "\n"
            "Groq could not generate a usable response "
            "after multiple attempts.\n\n"
            f"Last error: {last_error}\n"
            f"Model: {self.model}\n"
        )