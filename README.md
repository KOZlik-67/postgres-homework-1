# PostgreSQL. Домашнее задание № 1

В базе `north` три таблицы: сотрудники, клиенты и заказы. У каждого заказа есть ссылки на клиента и сотрудника. `create_tables.sql` создаёт таблицы, а `main.py` читает CSV и загружает записи через `psycopg2`. При повторном запуске строки обновляются по идентификатору.

## Как запустить

1. Создай базу в командной строке. PostgreSQL должен быть запущен.

   ```powershell
   createdb -h localhost -U postgres north
   ```

2. Открой базу `north` в pgAdmin и выполни `create_tables.sql` через **Query Tool**. Из терминала тот же SQL можно выполнить командой `psql -h localhost -U postgres -d north -v ON_ERROR_STOP=1 -f create_tables.sql`.
3. CSV уже находятся в папке `north_data` рядом с `main.py`. [Исходные файлы Skypro](https://github.com/skypro-008/postgres-homeworks/tree/main/homework-1/north_data)
4. Установи зависимость и запусти импорт. В PowerShell 7 команда `Read-Host` попросит пароль PostgreSQL.

   ```powershell
   python -m pip install -r requirements.txt
   $env:PGPASSWORD = Read-Host 'Пароль PostgreSQL' -MaskInput
   python main.py
   Remove-Item Env:PGPASSWORD
   ```

   По умолчанию скрипт подключается к локальной базе `north` пользователем `postgres`. Если настройки отличаются, задай `PGHOST`, `PGPORT`, `PGDATABASE` и `PGUSER`.

## Как проверить результат

Выполни запрос в **Query Tool** базы `north`:

```sql
SELECT
    (SELECT COUNT(*) FROM employees) AS employees,
    (SELECT COUNT(*) FROM customers) AS customers,
    (SELECT COUNT(*) FROM orders) AS orders;
```

Для исходных CSV результат — **9 сотрудников, 91 клиент и 830 заказов**.

Подробная инструкция, включая команды для Windows PowerShell 5.1: [RUN.md](RUN.md).

Проверено на PostgreSQL 16.4 и Python 3.13: создание таблиц, загрузка всех
930 записей, полное совпадение полей с CSV, повторная загрузка без дубликатов
и откат всей транзакции при нарушении внешнего ключа.
