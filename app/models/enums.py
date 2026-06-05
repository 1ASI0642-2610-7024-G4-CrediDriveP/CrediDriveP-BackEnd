import enum


class Currency(str, enum.Enum):
    PEN = "PEN"
    USD = "USD"


class RateType(str, enum.Enum):
    TEA = "TEA"
    TNA = "TNA"


class CapitalizationPeriod(str, enum.Enum):
    DAILY = "DAILY"
    MONTHLY = "MONTHLY"
    QUARTERLY = "QUARTERLY"
    SEMIANNUAL = "SEMIANNUAL"
    ANNUAL = "ANNUAL"


class GraceType(str, enum.Enum):
    NONE = "NONE"
    TOTAL = "TOTAL"
    PARTIAL = "PARTIAL"


class PaymentMethod(str, enum.Enum):
    FRENCH = "FRENCH"
    FRENCH_BALLOON = "FRENCH_BALLOON"


class LoanStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    SIMULATED = "SIMULATED"
    APPROVED = "APPROVED"
    ACTIVE = "ACTIVE"
    PAID = "PAID"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


class InsuranceType(str, enum.Enum):
    DESGRAVAMEN = "DESGRAVAMEN"
    VEHICULAR = "VEHICULAR"
    OTHER = "OTHER"


class InsuranceBase(str, enum.Enum):
    SALDO_INSOLUTO = "SALDO_INSOLUTO"
    VALOR_VEHICULO = "VALOR_VEHICULO"
    MONTO_PRESTAMO = "MONTO_PRESTAMO"


class CommissionPeriodicity(str, enum.Enum):
    MONTHLY = "MONTHLY"
    ONE_TIME = "ONE_TIME"
    ANNUAL = "ANNUAL"


class UserRole(str, enum.Enum):
    CLIENT = "CLIENT"
    OFFICER = "OFFICER"
    ADMIN = "ADMIN"


class VehicleCondition(str, enum.Enum):
    NEW = "NEW"
    USED = "USED"
