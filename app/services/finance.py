"""Núcleo de matemática financiera. Sigue fórmulas de Cap 4 del informe.

Todas las funciones reciben/devuelven floats. Conversión a Decimal para persistir
ocurre en el caller. Las tasas decimales (0.14 = 14%).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date
from dateutil.relativedelta import relativedelta
from typing import List, Optional

from app.models.enums import (
    RateType, CapitalizationPeriod, GraceType, PaymentMethod, InsuranceType, InsuranceBase
)


CAP_PERIODS_PER_YEAR = {
    CapitalizationPeriod.DAILY: 360,
    CapitalizationPeriod.MONTHLY: 12,
    CapitalizationPeriod.QUARTERLY: 4,
    CapitalizationPeriod.SEMIANNUAL: 2,
    CapitalizationPeriod.ANNUAL: 1,
}


def annual_to_monthly_effective(rate_annual: float, rate_type: RateType,
                                capitalization: CapitalizationPeriod) -> float:
    """Devuelve TEM (tasa efectiva mensual) decimal."""
    if rate_type == RateType.TEA:
        return (1 + rate_annual) ** (1 / 12) - 1
    m = CAP_PERIODS_PER_YEAR[capitalization]
    tea = (1 + rate_annual / m) ** m - 1
    return (1 + tea) ** (1 / 12) - 1


def french_payment(principal: float, tem: float, n: int) -> float:
    """Cuota constante del método francés vencido ordinario."""
    if tem == 0:
        return principal / n
    return principal * tem / (1 - (1 + tem) ** (-n))


def french_balloon_payment(principal: float, tem: float, n: int, balloon: float) -> float:
    """Cuota constante reservando un valor residual al final (Compra Inteligente)."""
    if tem == 0:
        return (principal - balloon) / n
    pv_balloon = balloon / ((1 + tem) ** n)
    return (principal - pv_balloon) * tem / (1 - (1 + tem) ** (-n))


@dataclass
class InsuranceSpec:
    type: InsuranceType
    rate: float
    base: InsuranceBase


@dataclass
class CommissionSpec:
    amount: float
    monthly: bool


@dataclass
class PlanSpec:
    rate_annual: float
    rate_type: RateType
    capitalization: CapitalizationPeriod
    term_months: int
    grace_type: GraceType
    grace_months: int
    payment_method: PaymentMethod
    balloon_percentage: Optional[float]
    cok_annual: float
    insurances: List[InsuranceSpec] = field(default_factory=list)
    commissions: List[CommissionSpec] = field(default_factory=list)


@dataclass
class PeriodRow:
    period_number: int
    due_date: date
    grace_applied: GraceType
    opening_balance: float
    interest: float
    principal: float
    insurance_desgravamen: float
    insurance_vehicular: float
    commission: float
    balloon: float
    total_payment: float
    closing_balance: float


def _insurance_amount(spec: InsuranceSpec, opening: float, vehicle_value: float,
                      original_principal: float) -> float:
    if spec.base == InsuranceBase.SALDO_INSOLUTO:
        return opening * spec.rate
    if spec.base == InsuranceBase.VALOR_VEHICULO:
        return vehicle_value * spec.rate
    return original_principal * spec.rate


def build_schedule(principal: float, vehicle_value: float,
                   plan: PlanSpec, start_date: date) -> List[PeriodRow]:
    tem = annual_to_monthly_effective(plan.rate_annual, plan.rate_type, plan.capitalization)
    n = plan.term_months
    gm = plan.grace_months
    paying_periods = n - gm

    balloon_amount = (plan.balloon_percentage * vehicle_value) \
        if plan.payment_method == PaymentMethod.FRENCH_BALLOON and plan.balloon_percentage else 0.0

    # Capital efectivo tras periodo de gracia
    if plan.grace_type == GraceType.TOTAL and gm > 0:
        principal_post_grace = principal * ((1 + tem) ** gm)
    else:
        principal_post_grace = principal

    if plan.payment_method == PaymentMethod.FRENCH_BALLOON:
        base_payment = french_balloon_payment(principal_post_grace, tem, paying_periods, balloon_amount)
    else:
        base_payment = french_payment(principal_post_grace, tem, paying_periods)

    rows: List[PeriodRow] = []
    opening = principal
    for k in range(1, n + 1):
        due = start_date + relativedelta(months=k)
        in_grace = k <= gm
        grace_applied = plan.grace_type if in_grace else GraceType.NONE
        interest = opening * tem

        if in_grace and plan.grace_type == GraceType.TOTAL:
            principal_pay = 0.0
            closing = opening + interest
            cuota_capital_interes = 0.0
        elif in_grace and plan.grace_type == GraceType.PARTIAL:
            principal_pay = 0.0
            closing = opening
            cuota_capital_interes = interest
        else:
            principal_pay = base_payment - interest
            principal_pay = max(0.0, principal_pay)
            closing = opening - principal_pay
            cuota_capital_interes = base_payment

        balloon_payment = 0.0
        if k == n and plan.payment_method == PaymentMethod.FRENCH_BALLOON:
            balloon_payment = closing  # residual = VF
            principal_pay += closing
            closing = 0.0

        desgravamen = 0.0
        vehicular = 0.0
        for ins in plan.insurances:
            amt = _insurance_amount(ins, opening, vehicle_value, principal)
            if ins.type == InsuranceType.DESGRAVAMEN:
                desgravamen += amt
            elif ins.type == InsuranceType.VEHICULAR:
                vehicular += amt

        commission_total = sum(c.amount for c in plan.commissions if c.monthly)

        total = cuota_capital_interes + balloon_payment + desgravamen + vehicular + commission_total

        rows.append(PeriodRow(
            period_number=k,
            due_date=due,
            grace_applied=grace_applied,
            opening_balance=opening,
            interest=interest,
            principal=principal_pay,
            insurance_desgravamen=desgravamen,
            insurance_vehicular=vehicular,
            commission=commission_total,
            balloon=balloon_payment,
            total_payment=total,
            closing_balance=closing,
        ))
        opening = closing

    return rows


def cash_flows_for_debtor(principal: float, schedule: List[PeriodRow]) -> List[float]:
    """Perspectiva deudor: t=0 recibe +P, en cada k paga -total_payment.

    VAN y TIR se calculan así, NO desde el inversionista (corrección del profe Rafael).
    """
    flows = [principal] + [-r.total_payment for r in schedule]
    return flows


def npv(rate_per_period: float, flows: List[float]) -> float:
    return sum(f / ((1 + rate_per_period) ** t) for t, f in enumerate(flows))


def irr(flows: List[float], guess: float = 0.01, max_iter: int = 200, tol: float = 1e-10) -> float:
    """Newton-Raphson."""
    r = guess
    for _ in range(max_iter):
        f = sum(c / (1 + r) ** t for t, c in enumerate(flows))
        df = sum(-t * c / (1 + r) ** (t + 1) for t, c in enumerate(flows))
        if df == 0:
            break
        r_next = r - f / df
        if abs(r_next - r) < tol:
            return r_next
        r = r_next
    return r


def monthly_to_annual_effective(tem: float) -> float:
    return (1 + tem) ** 12 - 1
