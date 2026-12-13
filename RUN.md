# Запуск домашней работы 1

## 1. Создание базы

Установить PostgreSQL вместе с pgAdmin. Из терминала подключиться к серверу:

```console
psql -h localhost -p 5432 -U postgres -d postgres
```

В psql выполнить:

```sql
CREATE DATABASE north;
```

Для выхода из psql: `\q`.

## 2. Создание таблиц

В pgAdmin выбрать базу **north**, открыть Query Tool и выполнить содержимое
`create_tables.sql`. Один клиент и один сотрудник могут иметь много заказов;
`orders.customer_id` и `orders.employee_id` — внешние ключи.

## 3. Загрузка данных

Из папки проекта установить зависимость:

```console
python -m pip install -r requirements.txt
```

В PowerShell задать параметры своего сервера и запустить скрипт:

```powershell
$env:PGHOST = "localhost"
$env:PGPORT = "5432"
$env:PGUSER = "postgres"
$env:PGDATABASE = "north"
$env:PGPASSWORD = Read-Host "Пароль пользователя postgres" -MaskInput
python main.py
Remove-Item Env:PGPASSWORD
```

`-MaskInput` доступен в PowerShell 7. В Windows PowerShell 5.1 вместо строки
с `-MaskInput` использовать:

```powershell
$password = Read-Host "Пароль пользователя postgres" -AsSecureString
$env:PGPASSWORD = [System.Net.NetworkCredential]::new("", $password).Password
```

Пароль в файлы проекта не записывается. Скрипт использует `psycopg2`;
пакет `psycopg2-binary` предоставляет этот модуль без отдельной сборки.
CSV находятся относительно `main.py`, поэтому скрипт можно запускать из другой папки.
При повторном запуске существующие строки обновляются по первичному ключу.
При ошибке загрузка всех трех таблиц откатывается.

Ожидаемый вывод после успешной фиксации транзакции:

```text
Импорт завершён. Сотрудники: 9, клиенты: 91, заказы: 830.
```

## 4. Проверка в pgAdmin

В Query Tool базы `north` выполнить:

```sql
SELECT 'employees' AS table_name, COUNT(*) AS row_count FROM employees
UNION ALL
SELECT 'customers', COUNT(*) FROM customers
UNION ALL
SELECT 'orders', COUNT(*) FROM orders;

SELECT * FROM employees ORDER BY employee_id;
SELECT * FROM customers ORDER BY customer_id;
SELECT * FROM orders ORDER BY order_id LIMIT 10;
```

Число строк после загрузки в пустые таблицы: 9, 91 и 830 соответственно.

