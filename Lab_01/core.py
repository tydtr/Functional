from typing import Callable, Iterable, TypedDict


class Employee(TypedDict):
    id: int
    name: str
    hours: float
    rate: float
    bonus: float
    status: str


class EmployeePayroll(Employee, total=False):
    base_salary: float
    bonus_amount: float
    gross_salary: float
    tax_amount: float
    net_salary: float


ActiveFn = Callable[[Employee], bool]
BonusFn = Callable[[Employee, float], float]
TaxFn = Callable[[float], float]


def calculate_base_salary(hours: float, rate: float) -> float:
    """Обчислює базову зарплату без бонусів і податків."""
    return hours * rate


def is_active_employee(employee: Employee) -> bool:
    """Перевіряє, чи працівник має активний статус."""
    return employee["status"] == "active"


def calculate_fixed_bonus(employee: Employee, base_salary: float) -> float:
    """Повертає бонус із запису працівника."""
    return employee["bonus"]


def calculate_tax(gross_salary: float, tax_rate: float) -> float:
    """Обчислює суму податку за заданою ставкою."""
    return gross_salary * tax_rate


def create_payroll_record(
    employee: Employee,
    base_salary: float,
    bonus_amount: float,
    gross_salary: float,
    tax_amount: float,
    net_salary: float,
) -> EmployeePayroll:
    """Створює новий запис, не змінюючи вхідний словник."""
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
    accept: ActiveFn,
    apply_bonus: BonusFn,
    apply_tax: TaxFn,
) -> Callable[[Iterable[Employee]], dict[str, object]]:
    """Фабрика функцій: повертає обробник із переданими політиками."""

    def process(employees: Iterable[Employee]) -> dict[str, object]:
        payroll: list[EmployeePayroll] = []

        for employee in employees:
            if not accept(employee):
                continue

            base_salary = calculate_base_salary(
                employee["hours"], employee["rate"]
            )
            bonus_amount = apply_bonus(employee, base_salary)
            gross_salary = base_salary + bonus_amount
            tax_amount = apply_tax(gross_salary)
            net_salary = gross_salary - tax_amount

            payroll.append(
                create_payroll_record(
                    employee,
                    base_salary,
                    bonus_amount,
                    gross_salary,
                    tax_amount,
                    net_salary,
                )
            )

        return {
            "count": len(payroll),
            "total_gross": sum(item["gross_salary"] for item in payroll),
            "total_tax": sum(item["tax_amount"] for item in payroll),
            "total_net": sum(item["net_salary"] for item in payroll),
            "payroll": payroll,
        }

    return process


def create_default_processor(tax_rate: float = 0.18):
    """Створює типовий обробник із бонусом із запису та заданим податком."""
    return make_payroll_processor(
        accept=is_active_employee,
        apply_bonus=calculate_fixed_bonus,
        apply_tax=lambda gross: calculate_tax(gross, tax_rate),
    )
