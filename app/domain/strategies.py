from collections.abc import Callable

from app.domain.models import CartItem

PricingStrategy = Callable[[list[CartItem]], float]


def regular_pricing(items: list[CartItem]) -> float:
    """Sin descuento: suma directa de líneas."""
    return round(sum(item.line_total for item in items), 2)


def vip_member_pricing(items: list[CartItem]) -> float:
    """15% de descuento global para clientes VIP."""
    subtotal = sum(item.line_total for item in items)
    return round(subtotal * 0.85, 2)


def bulk_volume_pricing(items: list[CartItem]) -> float:
    """20% de descuento en líneas con 10 o más unidades; 5% en el resto."""
    total = 0.0
    for item in items:
        factor = 0.80 if item.quantity >= 10 else 0.95
        total += item.line_total * factor
    return round(total, 2)


PRICING_STRATEGIES: dict[str, PricingStrategy] = {
    "regular": regular_pricing,
    "vip": vip_member_pricing,
    "bulk": bulk_volume_pricing,
}


def resolve_pricing_strategy(tier: str) -> PricingStrategy:
    strategy = PRICING_STRATEGIES.get(tier.strip().lower())
    if strategy is None:
        raise ValueError(f"Estrategia de precios desconocida: '{tier}'")
    return strategy
