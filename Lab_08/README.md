# Лабораторна робота №8 — варіант 2
## Тема
Логічні вирази: `Bool`, `And`, `Or`, `Not`.

Реалізовано незмінні dataclass-вузли, рекурсивний `Expr` через `Union`/`TypeAlias`, `Literal["and", "or", "not"]` для операторів, `Protocol` `Evaluable` для об'єктів, що можуть бути обчислені, а також чисті функції `eval_expr()`, `render()`, `node_count()` і `depth()` з `match/case`.

## Структура
`model.py`, `evaluator.py`, `pretty.py`, `main.py`, `tests/test_expr.py`, `mypy.ini`, `pyproject.toml`, `screenshots/`, `report/`.

## Запуск
```bash
python -m pip install -r requirements.txt
python main.py
pytest -q
mypy --strict .
```
