# Лабораторна робота 5 — варіант 2

## Тема
Лінивий потік простих чисел та вікна сусідніх простих.

## Реалізація
- `naturals()` — нескінченний потік натуральних чисел (`yield from itertools.count`).
- `prime_stream()` — нескінченний генератор простих чисел: інкрементальне решето
  Ератосфена зі словником «найближчих складених», без верхньої межі та без списку наперед.
- `primes_from(source)` — прості числа з довільного потоку натуральних методом пробного ділення
  (`takewhile` обмежує дільники умовою `p * p <= n`); джерело споживається по одному числу.
- `take`, `drop`, `sliding_window` — універсальні утиліти (`islice`, `deque(maxlen=k)`).
- `first_primes(n)`, `nth_prime(n)`, `primes_below(limit)`, `primes_from_value(start)` —
  `islice`, `takewhile`, `dropwhile`.
- `prime_windows(k)`, `prime_gaps()`, `twin_primes()`, `window_sums()` — вікна сусідніх простих.
- `prime_prefix_sums()` — префіксні суми через `itertools.accumulate`.

## Запуск (Windows)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python main.py
```

## Перевірки якості
```powershell
mypy
black --check .
ruff check .
```

Усі потоки обробляються ліниво: нескінченні генератори завжди обмежуються `take`,
`islice` або `takewhile`; список створюється лише для фінального виведення та в тестах.
Лінивість перевіряється тестами з джерелом-лічильником: для перших 5 простих із потоку
запитується рівно 10 чисел (2..11).
