from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CartItem:
    sku: str
    quantity: int
    unit_price: float

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("La cantidad debe ser mayor a cero.")
        if self.unit_price < 0:
            raise ValueError("El precio unitario no puede ser negativo.")

    @property
    def line_total(self) -> float:
        return round(self.quantity * self.unit_price, 2)


@dataclass(frozen=True, slots=True)
class PriceQuote:
    subtotal: float
    discounted_subtotal: float
    tax_amount: float
    final_total: float
    strategy_used: str
    country_code: str
