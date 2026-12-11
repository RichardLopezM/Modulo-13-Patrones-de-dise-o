from dataclasses import dataclass

from app.domain.models import CartItem, PriceQuote
from app.domain.ports import TaxProviderPort
from app.domain.strategies import resolve_pricing_strategy


@dataclass
class PricingService:
    tax_provider: TaxProviderPort

    def quote(
        self,
        items: list[CartItem],
        *,
        customer_tier: str = "regular",
        country_code: str = "MX",
    ) -> PriceQuote:
        if not items:
            raise ValueError("El carrito no puede estar vacío.")

        subtotal = round(sum(item.line_total for item in items), 2)
        strategy = resolve_pricing_strategy(customer_tier)
        discounted = strategy(items)

        tax_rate = self.tax_provider.get_tax_rate(country_code)
        tax_amount = round(discounted * tax_rate, 2)
        final_total = round(discounted + tax_amount, 2)

        return PriceQuote(
            subtotal=subtotal,
            discounted_subtotal=discounted,
            tax_amount=tax_amount,
            final_total=final_total,
            strategy_used=customer_tier.strip().lower(),
            country_code=country_code.strip().upper(),
        )
