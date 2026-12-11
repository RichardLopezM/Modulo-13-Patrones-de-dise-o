import pytest

from app.adapters.cached_tax import CachedTaxProviderDecorator
from app.adapters.external_tax_sdk import LegacyFiscalClient
from app.adapters.tax_adapter import LegacyTaxAdapter
from app.domain.models import CartItem
from app.domain.strategies import (
    bulk_volume_pricing,
    regular_pricing,
    vip_member_pricing,
)
from app.services.pricing_service import PricingService


class FakeClock:
    """Reloj determinista para probar expiración de TTL sin usar time.sleep()."""

    def __init__(self, initial: float = 100.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


# --- 1. Pruebas de Strategy ---


def test_pricing_strategies_calculations() -> None:
    items = [
        CartItem(sku="KB-01", quantity=10, unit_price=100.0),  # 1000.0
        CartItem(sku="MS-02", quantity=2, unit_price=50.0),  # 100.0
    ]
    assert regular_pricing(items) == 1100.0
    assert vip_member_pricing(items) == 935.0
    # 1000 * 0.80 (bulk >= 10) + 100 * 0.95 = 800 + 95 = 895.0
    assert bulk_volume_pricing(items) == 895.0


# --- 2. Pruebas de Adapter ---


def test_legacy_tax_adapter_translates_sdk_response() -> None:
    sdk = LegacyFiscalClient()
    adapter = LegacyTaxAdapter(sdk_client=sdk)

    assert adapter.get_tax_rate("mx") == 0.16
    assert adapter.get_tax_rate(" es ") == 0.21
    assert sdk.remote_calls == 2


# --- 3. Pruebas de Decorator de Caché ---


def test_cached_tax_decorator_hits_cache_and_expires_by_ttl() -> None:
    sdk = LegacyFiscalClient()
    adapter = LegacyTaxAdapter(sdk_client=sdk)
    clock = FakeClock(initial=1000.0)
    cached_provider = CachedTaxProviderDecorator(
        wrapped=adapter,
        ttl_seconds=30.0,
        clock=clock,
    )

    # Primera consulta: miss de caché -> llama al SDK
    assert cached_provider.get_tax_rate("MX") == 0.16
    assert sdk.remote_calls == 1

    # Segunda consulta dentro del TTL: hit de caché -> 0 llamadas nuevas
    clock.advance(15.0)
    assert cached_provider.get_tax_rate("mx") == 0.16
    assert sdk.remote_calls == 1

    # Consulta tras expirar el TTL (30s): miss -> vuelve a consultar SDK
    clock.advance(20.0)
    assert cached_provider.get_tax_rate("MX") == 0.16
    assert sdk.remote_calls == 2


# --- 4. Prueba Integrada (Service + Strategy + Decorator + Adapter) ---


def test_pricing_service_end_to_end_with_cached_adapter() -> None:
    sdk = LegacyFiscalClient()
    adapter = LegacyTaxAdapter(sdk_client=sdk)
    cached_tax = CachedTaxProviderDecorator(wrapped=adapter, ttl_seconds=60.0)
    service = PricingService(tax_provider=cached_tax)

    cart = [CartItem(sku="MON-4K", quantity=2, unit_price=500.0)]  # Subtotal: 1000.0

    quote_1 = service.quote(cart, customer_tier="vip", country_code="MX")
    assert quote_1.subtotal == 1000.0
    assert quote_1.discounted_subtotal == 850.0
    assert quote_1.tax_amount == 136.0
    assert quote_1.final_total == 986.0
    assert sdk.remote_calls == 1

    # Segunda cotización para el mismo país reutiliza la tasa cacheada
    quote_2 = service.quote(cart, customer_tier="regular", country_code="MX")
    assert quote_2.final_total == 1160.0
    assert sdk.remote_calls == 1


def test_pricing_service_rejects_unknown_strategy() -> None:
    service = PricingService(tax_provider=LegacyTaxAdapter(LegacyFiscalClient()))
    cart = [CartItem(sku="USB-C", quantity=1, unit_price=20.0)]

    with pytest.raises(ValueError, match="desconocida"):
        service.quote(cart, customer_tier="platinum")
