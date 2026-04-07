import requests


class GrokService:
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.model = model

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _candidate_models(self) -> list[str]:
        ordered = [self.model, "grok-4-0709", "grok-2-latest"]
        seen = set()
        unique = []
        for m in ordered:
            if m and m not in seen:
                seen.add(m)
                unique.append(m)
        return unique

    def _post_responses(self, input_text: str, timeout: int) -> tuple[int, dict | None, str]:
        last_status = 0
        last_data = None
        last_model = self.model
        for model in self._candidate_models():
            payload = {
                "model": model,
                "input": input_text,
                "max_output_tokens": 120,
            }
            resp = requests.post(
                f"{self.base_url}/responses",
                headers=self._headers(),
                json=payload,
                timeout=timeout,
            )
            last_status = resp.status_code
            last_model = model
            try:
                last_data = resp.json()
            except Exception:
                last_data = None

            if resp.status_code == 200:
                if model != self.model:
                    self.model = model
                return resp.status_code, last_data, model
            if resp.status_code not in (400, 404):
                return resp.status_code, last_data, model
        return last_status, last_data, last_model

    def fetch_balance(self) -> str:
        if not self.api_key:
            return "Grok key missing"
        try:
            status, data, model = self._post_responses("ping", timeout=20)
            if status == 200:
                return f"Connected ({model})"
            if status in (401, 403):
                message = ""
                if isinstance(data, dict):
                    message = str(data.get("error", "")).lower()
                if "doesn't have any credits" in message or "credits or licenses" in message:
                    return "Unavailable (xAI team has no credits/license)"
                return "Unavailable (check Grok API key access)"
            if status in (400, 404):
                return "Unavailable (model not found; update GROK_MODEL)"
            message = ""
            if isinstance(data, dict):
                message = data.get("error", {}).get("message", "") or data.get("message", "")
            return f"Grok unavailable ({status}) {message}".strip()
        except Exception as exc:
            return f"Grok error: {exc}"

    def improve_text(self, text: str) -> str:
        if not self.api_key or not text.strip():
            return text

        try:
            status, data, _model = self._post_responses(
                "Improve spelling and grammar only. Keep meaning unchanged.\n\n"
                f"Text: {text}",
                timeout=45,
            )
            if status != 200 or not isinstance(data, dict):
                return text
            output_text = data.get("output_text")
            if isinstance(output_text, str) and output_text.strip():
                return output_text.strip()
            return text
        except Exception:
            return text
