import time
from collections.abc import Callable

from app.domain.ports import TaxProviderPort


class CachedTaxProviderDecorator:
    """Decorator estructural que añade caché con TTL a cualquier TaxProviderPort."""

    def __init__(
        self,
        wrapped: TaxProviderPort,
        ttl_seconds: float = 60.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._wrapped = wrapped
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._cache: dict[str, tuple[float, float]] = {}

    def get_tax_rate(self, country_code: str) -> float:
        key = country_code.strip().upper()
        now = self._clock()

        if key in self._cache:
            rate, expires_at = self._cache[key]
            if now < expires_at:
                return rate

        fresh_rate = self._wrapped.get_tax_rate(key)
        self._cache[key] = (fresh_rate, now + self._ttl_seconds)
        return fresh_rate

    def invalidate(self, country_code: str | None = None) -> None:
        if country_code is None:
            self._cache.clear()
        else:
            self._cache.pop(country_code.strip().upper(), None)
