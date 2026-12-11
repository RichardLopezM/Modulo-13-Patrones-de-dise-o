class LegacyFiscalClient:
    """Cliente externo de terceros que no podemos modificar."""

    def __init__(self) -> None:
        self.remote_calls: int = 0
        self._rates_percent: dict[str, int] = {
            "MX": 16,
            "US": 8,
            "ES": 21,
            "CO": 19,
        }

    def fetch_vat_payload(self, query: dict[str, str]) -> dict[str, object]:
        self.remote_calls += 1
        iso = query.get("iso_country", "")
        if iso not in self._rates_percent:
            raise LookupError(f"País no soportado por SDK fiscal: {iso}")
        return {"iso": iso, "vat_percent": self._rates_percent[iso], "status": "OK"}
