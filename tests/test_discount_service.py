import pytest
from domain.discount_service import (
    DiscountService,
    InsufficientBalanceException,
    InvalidCouponException
)


def test_apply_discount_success():
    service = DiscountService()
    result = service.apply_discount("BLACK50", 100, 100)
    assert result == 50


def test_apply_discount_insufficient_balance():
    service = DiscountService()

    with pytest.raises(InsufficientBalanceException):
        service.apply_discount("BLACK50", 100, 0)


def test_apply_discount_invalid_coupon():
    service = DiscountService()

    with pytest.raises(InvalidCouponException):
        service.apply_discount("INVALID", 100, 100)