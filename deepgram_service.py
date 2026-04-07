import requests


class DeepgramService:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key.strip()
        self.base_url = "https://api.deepgram.com"

    def _headers(self) -> dict:
        return {"Authorization": f"Token {self.api_key}"}

    def fetch_balance(self) -> str:
        if not self.api_key:
            return "Deepgram key missing"

        # Deepgram balance/credits endpoints can vary by account/API version.
        candidates = [
            f"{self.base_url}/v1/manage/balances",
            f"{self.base_url}/v1/balances",
            f"{self.base_url}/v1/credits",
        ]
        try:
            for url in candidates:
                resp = requests.get(url, headers=self._headers(), timeout=15)
                if resp.status_code != 200:
                    continue

                data = resp.json()

                balances = data.get("balances")
                if isinstance(balances, list) and balances:
                    amount = balances[0].get("amount")
                    unit = balances[0].get("unit", "USD")
                    if amount is not None:
                        return f"{amount} {unit}"

                for key in ("balance", "credits", "remaining", "remaining_credits"):
                    if key in data:
                        return str(data[key])

                return "Deepgram connected (balance format unknown)"

            # Fallback validity check so users know whether key works.
            check = requests.get(f"{self.base_url}/v1/projects", headers=self._headers(), timeout=15)
            if check.status_code == 200:
                return "Connected (balance endpoint unavailable for this key)"
            if check.status_code in (401, 403):
                return f"Deepgram key invalid/forbidden ({check.status_code})"
            return f"Deepgram balance unavailable ({check.status_code})"
        except Exception as exc:
            return f"Deepgram error: {exc}"

    def transcribe_wav(self, wav_bytes: bytes, language: str = "en") -> str:
        if not self.api_key:
            return "Deepgram key missing"

        url = (
            f"{self.base_url}/v1/listen"
            f"?model=nova-2&smart_format=true&language={language}"
        )
        headers = {
            "Authorization": f"Token {self.api_key}",
            "Content-Type": "audio/wav",
        }
        try:
            resp = requests.post(url, headers=headers, data=wav_bytes, timeout=60)
            if resp.status_code != 200:
                return f"Transcription failed: {resp.status_code} - {resp.text}"
            data = resp.json()
            return (
                data.get("results", {})
                .get("channels", [{}])[0]
                .get("alternatives", [{}])[0]
                .get("transcript", "")
            ) or "(no speech recognized)"
        except Exception as exc:
            return f"Transcription error: {exc}"
