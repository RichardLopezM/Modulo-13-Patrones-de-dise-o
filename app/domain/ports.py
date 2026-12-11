from typing import Protocol


class TaxProviderPort(Protocol):
    """Puerto estructural para consultar la tasa de impuesto (ej. 0.16 para 16%)."""

    def get_tax_rate(self, country_code: str) -> float: ...
