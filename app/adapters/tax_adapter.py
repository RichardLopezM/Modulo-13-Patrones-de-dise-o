from app.adapters.external_tax_sdk import LegacyFiscalClient


class LegacyTaxAdapter:
    """Adapta LegacyFiscalClient al contrato estructural TaxProviderPort."""

    def __init__(self, sdk_client: LegacyFiscalClient) -> None:
        self._sdk = sdk_client

    def get_tax_rate(self, country_code: str) -> float:
        normalized_code = country_code.strip().upper()
        response = self._sdk.fetch_vat_payload({"iso_country": normalized_code})
        raw_percent = response.get("vat_percent")
        if isinstance(raw_percent, int | float):
            return round(float(raw_percent) / 100.0, 4)
        raise RuntimeError("Respuesta inválida del proveedor fiscal externo.")
