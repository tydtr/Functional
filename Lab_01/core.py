from typing import Callable, TypedDict


class Employee(TypedDict):
    id: int
    name: str
    hours: float
    rate: float
    bonus: float
    active: bool


class PayrollRecord(Employee, total=False):
    base_salary: float
    bonus_amount: float
    gross_salary: float
    tax_amount: float
    net_salary: float


BonusFn = Callable[[float, float], float]
TaxFn = Callable[[float], float]
FilterFn = Callable[[Employee], bool]


def calculate_base_salary(hours: float, rate: float) -> float:
    return hours * rate


def calculate_bonus(base_salary: float, bonus_percent: float) -> float:
    return base_salary * bonus_percent / 100


def calculate_tax(gross_salary: float, tax_percent: float) -> float:
    return gross_salary * tax_percent / 100


def with_payroll_data(
    employee: Employee,
    base_salary: float,
    bonus_amount: float,
    gross_salary: float,
    tax_amount: float,
    net_salary: float,
) -> PayrollRecord:
    return {
        **employee,
        "base_salary": base_salary,
        "bonus_amount": bonus_amount,
        "gross_salary": gross_salary,
        "tax_amount": tax_amount,
        "net_salary": net_salary,
    }


def make_payroll_processor(
    *,
    is_eligible: FilterFn,
    apply_bonus: BonusFn,
    apply_tax: TaxFn,
) -> Callable[[list[Employee]], dict[str, object]]:
    def process(employees: list[Employee]) -> dict[str, object]:
        payroll: list[PayrollRecord] = []

        for employee in employees:
            if not is_eligible(employee):
                continue

            base = calculate_base_salary(employee["hours"], employee["rate"])
            bonus_amount = apply_bonus(base, employee["bonus"])
            gross = base + bonus_amount
            tax_amount = apply_tax(gross)
            net = gross - tax_amount

            payroll.append(
                with_payroll_data(
                    employee, base, bonus_amount, gross, tax_amount, net
                )
            )

        total_payroll = sum(record["net_salary"] for record in payroll)
        return {
            "count": len(payroll),
            "total_payroll": total_payroll,
            "employees": payroll,
        }

    return process
