from copy import deepcopy

import pytest

from core import (
    calculate_base_salary,
    calculate_fixed_bonus,
    calculate_tax,
    create_default_processor,
    is_active_employee,
    make_payroll_processor,
)


@pytest.fixture
def sample_employees():
    return [
        {
            "id": 1,
            "name": "Олена",
            "hours": 160.0,
            "rate": 200.0,
            "bonus": 2000.0,
            "status": "active",
        },
        {
            "id": 2,
            "name": "Іван",
            "hours": 100.0,
            "rate": 150.0,
            "bonus": 500.0,
            "status": "inactive",
        },
    ]


def test_calculate_base_salary():
    assert calculate_base_salary(160.0, 200.0) == 32000.0


def test_active_employee_filter(sample_employees):
    assert is_active_employee(sample_employees[0]) is True
    assert is_active_employee(sample_employees[1]) is False


def test_bonus_and_tax_policies(sample_employees):
    employee = sample_employees[0]
    base = calculate_base_salary(employee["hours"], employee["rate"])
    assert calculate_fixed_bonus(employee, base) == 2000.0
    assert calculate_tax(34000.0, 0.18) == pytest.approx(6120.0)


def test_referential_transparency(sample_employees):
    processor = create_default_processor()
    assert processor(sample_employees) == processor(sample_employees)


def test_no_mutation(sample_employees):
    original = deepcopy(sample_employees)
    create_default_processor()(sample_employees)
    assert sample_employees == original


def test_callable_policies(sample_employees):
    processor = make_payroll_processor(
        accept=lambda employee: employee["status"] == "active",
        apply_bonus=lambda employee, base: base * 0.10,
        apply_tax=lambda gross: gross * 0.20,
    )
    result = processor(sample_employees)
    row = result["payroll"][0]
    assert row["base_salary"] == 32000.0
    assert row["bonus_amount"] == 3200.0
    assert row["gross_salary"] == 35200.0
    assert row["tax_amount"] == 7040.0
    assert row["net_salary"] == 28160.0


def test_only_active_employees_are_processed(sample_employees):
    result = create_default_processor()(sample_employees)
    assert result["count"] == 1
    assert [row["name"] for row in result["payroll"]] == ["Олена"]


def test_new_records_are_returned(sample_employees):
    result = create_default_processor()(sample_employees)
    row = result["payroll"][0]
    assert "net_salary" not in sample_employees[0]
    assert row is not sample_employees[0]


def test_empty_input():
    result = create_default_processor()([])
    assert result == {
        "count": 0,
        "total_gross": 0,
        "total_tax": 0,
        "total_net": 0,
        "payroll": [],
    }
