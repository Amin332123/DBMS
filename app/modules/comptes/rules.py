from decimal import Decimal

from app.modules.comptes.models import TypeCompte


WITHDRAWAL_LIMITS = {
    TypeCompte.COURANT: {
        "operation": Decimal("2000.00"),
        "daily": Decimal("5000.00"),
    },
    TypeCompte.EPARGNE: {
        "operation": Decimal("500.00"),
        "daily": Decimal("1000.00"),
    },
}