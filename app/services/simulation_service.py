from decimal import Decimal
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models import (
    Vehicle, LoanPlan, Loan, PaymentSchedule, IndicatorResult,
    Currency, LoanStatus,
)
from app.schemas.loan_schema import SimulationRequest, SimulationResponse, ScheduleItem, IndicatorBlock
from app.services.finance import (
    PlanSpec, InsuranceSpec, CommissionSpec,
    build_schedule, cash_flows_for_debtor, npv, irr,
    annual_to_monthly_effective, monthly_to_annual_effective,
)


def _plan_to_spec(plan: LoanPlan) -> PlanSpec:
    insurances = [
        InsuranceSpec(type=link.insurance.type, rate=float(link.insurance.rate), base=link.insurance.base)
        for link in plan.insurances
    ]
    commissions = [
        CommissionSpec(amount=float(link.commission.amount),
                       monthly=link.commission.periodicity.value == "MONTHLY")
        for link in plan.commissions
    ]
    return PlanSpec(
        rate_annual=float(plan.interest_rate),
        rate_type=plan.rate_type,
        capitalization=plan.capitalization,
        term_months=plan.term_months,
        grace_type=plan.grace_type,
        grace_months=plan.grace_months,
        payment_method=plan.payment_method,
        balloon_percentage=float(plan.balloon_percentage) if plan.balloon_percentage else None,
        cok_annual=float(plan.cok_annual),
        insurances=insurances,
        commissions=commissions,
    )


def simulate(req: SimulationRequest, db: Session, persist: bool = False, user_id: Optional[int] = None) -> SimulationResponse:
    vehicle = db.query(Vehicle).get(req.vehicle_id)
    if not vehicle or not vehicle.is_active:
        raise HTTPException(404, "Vehículo no encontrado")
    plan = db.query(LoanPlan).get(req.plan_id)
    if not plan or not plan.is_active:
        raise HTTPException(404, "Plan no encontrado")

    vehicle_value = float(vehicle.price)
    down = float(req.down_payment)
    if down > vehicle_value:
        raise HTTPException(400, "Cuota inicial supera el precio del vehículo")
    if (vehicle_value - down) / vehicle_value > 0.80 and down < vehicle_value * 0.20:
        raise HTTPException(400, "Inicial mínima 20% del valor del vehículo")

    amount_financed = vehicle_value - down
    spec = _plan_to_spec(plan)

    rows = build_schedule(amount_financed, vehicle_value, spec, req.start_date)

    flows = cash_flows_for_debtor(amount_financed, rows)
    cok_monthly = annual_to_monthly_effective(spec.cok_annual, plan.rate_type, plan.capitalization)
    van_value = npv(cok_monthly, flows)
    tir_m = irr(flows)
    tir_a = monthly_to_annual_effective(tir_m)
    tcea = tir_a

    monthly_base = next((r.total_payment for r in rows if r.grace_applied.value == "NONE"), rows[0].total_payment)

    response = SimulationResponse(
        loan_id=None,
        name=req.name,
        currency=plan.currency,
        amount_financed=amount_financed,
        monthly_payment_base=monthly_base,
        schedule=[ScheduleItem(**r.__dict__) for r in rows],
        indicators=IndicatorBlock(
            van=van_value, tir_monthly=tir_m, tir_annual=tir_a,
            tcea=tcea, cok_used=spec.cok_annual,
        ),
        status=LoanStatus.SIMULATED,
    )

    if persist:
        if not req.client_id:
            raise HTTPException(400, "client_id requerido para persistir")
        loan = Loan(
            client_id=req.client_id,
            vehicle_id=req.vehicle_id,
            plan_id=req.plan_id,
            name=req.name,
            down_payment=Decimal(str(down)),
            amount_financed=Decimal(str(amount_financed)),
            currency=plan.currency,
            exchange_rate=req.exchange_rate,
            start_date=req.start_date,
            status=LoanStatus.SIMULATED,
        )
        db.add(loan)
        db.flush()
        for r in rows:
            db.add(PaymentSchedule(
                loan_id=loan.id,
                period_number=r.period_number,
                due_date=r.due_date,
                grace_applied=r.grace_applied,
                opening_balance=Decimal(str(round(r.opening_balance, 2))),
                interest=Decimal(str(round(r.interest, 2))),
                principal=Decimal(str(round(r.principal, 2))),
                insurance_desgravamen=Decimal(str(round(r.insurance_desgravamen, 2))),
                insurance_vehicular=Decimal(str(round(r.insurance_vehicular, 2))),
                commission=Decimal(str(round(r.commission, 2))),
                balloon=Decimal(str(round(r.balloon, 2))),
                total_payment=Decimal(str(round(r.total_payment, 2))),
                closing_balance=Decimal(str(round(r.closing_balance, 2))),
            ))
        db.add(IndicatorResult(
            loan_id=loan.id,
            van=Decimal(str(round(van_value, 4))),
            tir_monthly=Decimal(str(round(tir_m, 8))),
            tir_annual=Decimal(str(round(tir_a, 8))),
            tcea=Decimal(str(round(tcea, 8))),
            cok_used=Decimal(str(round(spec.cok_annual, 8))),
        ))
        db.commit()
        response.loan_id = loan.id

    return response
