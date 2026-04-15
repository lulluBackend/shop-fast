
## Política de Quality Gate (Baseada na IEEE 730)

**Objetivo:** impedir falhas sistêmicas em produção através de enforcement automatizado no pipeline de CI/CD.

### Regra Imutável 1 — Validação Transacional Obrigatória (Business Rule Gate)
**Definição:**  
Nenhuma feature que envolva transação financeira (cupom, pagamento, frete) pode ser integrada à branch `main` sem testes automatizados cobrindo:
- Validação de saldo
- Validação de cupom
- Consistência da transação

**Enforcement (automatizado):**
- Pipeline CI bloqueia merge se:
  - Cobertura de testes < 90% nos módulos financeiros
  - Testes de integração de pagamento não executarem com sucesso

---

### Regra Imutável 2 — Proibição de Lógica Crítica em Camadas de Interface
**Definição:**  
É proibida a implementação de regras de negócio (ex: aplicação de desconto) em camadas de UI (frontend/controller).

**Enforcement (automatizado):**
- Análise estática (lint + rule customizada) bloqueia:
  - Uso de cálculo de desconto fora da camada de serviço
- Code review obrigatório com checklist SQA:
  - “Existe separação clara entre UI e domínio?”

---

## Sumário Executivo (Gestão de Risco)

**Classificação do erro (Matriz Probabilidade × Impacto):**
- **Probabilidade:** Alta (ausência de validação sistêmica)
- **Impacto:** Crítico (perda financeira direta + falha logística massiva)

**Risco:** EXTREMO (Alta × Crítico)

**Justificativa SQA (redução do Change Failure Rate):**  
O SQA implementado atua na origem do problema ao impedir que código sem validação transacional chegue à produção. As regras de Quality Gate garantem que toda operação financeira seja validada de forma consistente e testada antes do deploy.

Além disso, a separação obrigatória de responsabilidades elimina o “achismo” na interface, garantindo que decisões críticas estejam centralizadas, testáveis e auditáveis, reduzindo drasticamente falhas em mudanças (Change Failure Rate – DORA).

---

## Código Refatorado (Clean Code + Isolamento de Regra)

### Estrutura sugerida:
```
/domain
  discount_service.py
/tests
  test_discount_service.py
```

### Regra de negócio isolada (Clean Code)

```python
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
```

---

### Teste obrigatório (exemplo mínimo)

```python
import pytest
from domain.discount_service import DiscountService, InsufficientBalanceException

def test_apply_discount_success():
    service = DiscountService()
    result = service.apply_discount("BLACK50", 100, 100)
    assert result == 50

def test_apply_discount_insufficient_balance():
    service = DiscountService()

    with pytest.raises(InsufficientBalanceException):
        service.apply_discount("BLACK50", 100, 0)
```

---

## Resultado Final (Postura SQA)

- Falha anterior: ausência de validação → **corrigida na origem**
- Governança aplicada: **Quality Gate com bloqueio real**
- Código: **isolado, testável, auditável**
- Processo: **preventivo (SQA), não reativo (SQC)**
