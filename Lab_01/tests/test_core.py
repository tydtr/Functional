from copy import deepcopy

from core import Employee, make_payroll_processor


def create_processor():
    return make_payroll_processor(
        is_eligible=lambda employee: employee["active"],
        apply_bonus=lambda salary, percent: salary * percent / 100,
        apply_tax=lambda gross: gross * 0.18,
    )


def sample_employees() -> list[Employee]:
    return [
        {
            "id": 1, "name": "Ivan", "hours": 100,
            "rate": 200, "bonus": 10, "active": True,
        },
        {
            "id": 2, "name": "Olena", "hours": 80,
            "rate": 150, "bonus": 5, "active": False,
        },
    ]


def test_only_active_employees_are_processed():
    result = create_processor()(sample_employees())
    assert result["count"] == 1
    assert result["employees"][0]["name"] == "Ivan"


def test_salary_calculation_is_correct():
    result = create_processor()(sample_employees())
    employee = result["employees"][0]

    assert employee["base_salary"] == 20000
    assert employee["bonus_amount"] == 2000
    assert employee["gross_salary"] == 22000
    assert employee["tax_amount"] == 3960
    assert employee["net_salary"] == 18040
    assert result["total_payroll"] == 18040


def test_referential_transparency():
    employees = sample_employees()
    processor = create_processor()

    assert processor(employees) == processor(employees)


def test_input_is_not_mutated():
    employees = sample_employees()
    original = deepcopy(employees)

    create_processor()(employees)

    assert employees == original


def test_callable_policies_can_be_changed():
    processor = make_payroll_processor(
        is_eligible=lambda employee: employee["active"],
        apply_bonus=lambda salary, percent: 500,
        apply_tax=lambda gross: 0,
    )
    result = processor(sample_employees())

    assert result["employees"][0]["bonus_amount"] == 500
    assert result["employees"][0]["net_salary"] == 20500
