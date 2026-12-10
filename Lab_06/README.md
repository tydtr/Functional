# Лабораторна робота 6 — варіант 2

## Тема
Надійний клієнт зовнішнього API: замикання для конфігурації endpoint, `@retries` та `@timed`.

## Завдання
Імітувати нестабільний API, повторювати запит після `TimeoutError` / `ConnectionError`
із експоненційним backoff і jitter, вимірювати час виконання. Залежності `sleep`, `clock`,
`logger` і `random_fn` ін'єктуються, тому тести детерміновані й не мають реальних затримок.

## Реалізація
- `closures.py`: `make_endpoint()` (конфігурація endpoint у closure), `make_logger()`,
  `make_counter()` (стан через `nonlocal`) та `make_fake_time()` (спільний «поточний час»
  для `clock` і `sleep`).
- `decorators.py`: параметризовані `timed`, `retries` і композиція `reliable`, усі з
  `functools.wraps`, `ParamSpec` і `TypeVar`.
- `app.py`: імітація нестабільного API (`make_flaky_transport`), клієнт `build_client`
  та демонстрація чотирьох сценаріїв; `main.py` — точка входу.
- `tests/`: перевірки замикань, декораторів (метадані, backoff, jitter, винятки) і клієнта.

## Затримка між спробами
`wait = delay * backoff ** (attempt - 1) + random_fn() * jitter`. Для `delay=0.1`,
`backoff=2.0` отримуємо 0.1 с, 0.2 с, … плюс шум. Винятки, не вказані в `exceptions`
(наприклад, `ApiError` для HTTP 404), пробрасуються одразу без повторів.

## Порядок декораторів
Декоратори застосовуються знизу вгору. У `build_client` зовнішній `@timed` вимірює усі
спроби разом із затримками (один запис у лозі); якби `@timed` стояв усередині `@retries`,
лог містив би запис для кожної спроби без часу очікування. Це підтверджують тести.

## Запуск (Windows)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python main.py
```

## Перевірка якості
```powershell
mypy
black --check .
ruff check .
```

У тестах `sleep`, `clock`, `logger` і `random_fn` підмінюються, тому реальних затримок
і мережевих викликів немає.
