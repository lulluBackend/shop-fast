class InsufficientBalanceException(Exception):
    pass


class InvalidCouponException(Exception):
    pass


class DiscountService:

    VALID_COUPONS = {
        "BLACK50": 0.5
    }

    def apply_discount(self, coupon_code: str, cart_total: float, user_balance: float) -> float:
        self._validate_coupon(coupon_code)
        self._validate_balance(cart_total, user_balance)

        discount_rate = self.VALID_COUPONS[coupon_code]
        return cart_total * (1 - discount_rate)

    def _validate_coupon(self, coupon_code: str):
        if coupon_code not in self.VALID_COUPONS:
            raise InvalidCouponException("Cupom inválido")

    def _validate_balance(self, cart_total: float, user_balance: float):
        if user_balance < cart_total:
            raise InsufficientBalanceException("Saldo insuficiente para aplicar desconto")