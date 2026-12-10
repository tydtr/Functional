from core import create_default_processor


# Демонстраційні дані. Вони передаються в чисте ядро як звичайні аргументи.
employees = [
    {
        "id": 1,
        "name": "Олександр",
        "hours": 160.0,
        "rate": 200.0,
        "bonus": 2500.0,
        "status": "active",
    },
    {
        "id": 2,
        "name": "Марія",
        "hours": 150.0,
        "rate": 180.0,
        "bonus": 1800.0,
        "status": "active",
    },
    {
        "id": 3,
        "name": "Андрій",
        "hours": 120.0,
        "rate": 170.0,
        "bonus": 1000.0,
        "status": "inactive",
    },
]


def render_report(result: dict[str, object]) -> None:
    """Оболонка I/O: виводить результат, не бере участі в обчисленнях."""
    print("\n" + "=" * 58)
    print("                 РОЗРАХУНОК ЗАРОБІТНОЇ ПЛАТИ")
    print("=" * 58)
    print(f"Активних працівників: {result['count']}")
    print(f"Загальна сума до оподаткування: {result['total_gross']:.2f} грн")
    print(f"Усього податку: {result['total_tax']:.2f} грн")
    print(f"Загалом до виплати: {result['total_net']:.2f} грн")
    print("\nДеталізація:")
    print("-" * 58)

    for employee in result["payroll"]:
        print(
            f"{employee['name']}: базова зарплата "
            f"{employee['base_salary']:.2f} грн, "
            f"бонус {employee['bonus_amount']:.2f} грн, "
            f"податок {employee['tax_amount']:.2f} грн, "
            f"до виплати {employee['net_salary']:.2f} грн"
        )

    print("=" * 58)


def main() -> None:
    processor = create_default_processor(tax_rate=0.18)
    result = processor(employees)
    render_report(result)


if __name__ == "__main__":
    main()
