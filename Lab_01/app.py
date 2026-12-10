from core import Employee, make_payroll_processor


def render_report(result: dict[str, object]) -> None:
    print("PAYROLL REPORT")
    print("-" * 50)

    for employee in result["employees"]:
        print(
            f'{employee["name"]}: '
            f'base={employee["base_salary"]:.2f}, '
            f'bonus={employee["bonus_amount"]:.2f}, '
            f'tax={employee["tax_amount"]:.2f}, '
            f'net={employee["net_salary"]:.2f}'
        )

    print("-" * 50)
    print(f'Active employees: {result["count"]}')
    print(f'Total payroll: {result["total_payroll"]:.2f}')


def main() -> None:
    employees: list[Employee] = [
        {
            "id": 1, "name": "Ivan", "hours": 160,
            "rate": 200, "bonus": 10, "active": True,
        },
        {
            "id": 2, "name": "Olena", "hours": 150,
            "rate": 180, "bonus": 5, "active": True,
        },
        {
            "id": 3, "name": "Petro", "hours": 120,
            "rate": 190, "bonus": 15, "active": False,
        },
    ]

    processor = make_payroll_processor(
        is_eligible=lambda employee: employee["active"],
        apply_bonus=lambda salary, percent: salary * percent / 100,
        apply_tax=lambda gross: gross * 18 / 100,
    )

    result = processor(employees)
    render_report(result)


if __name__ == "__main__":
    main()
