import ast
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
root = pathlib.Path(__file__).resolve().parents[2]

enums = {}
for rel in ("backend/app/models.py", "backend/app/booking_rules.py"):
    tree = ast.parse((root / rel).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and any(
            isinstance(base, ast.Name) and base.id == "StrEnum" for base in node.bases
        ):
            values = [
                item.value.value
                for item in node.body
                if isinstance(item, ast.Assign)
                and len(item.targets) == 1
                and isinstance(item.targets[0], ast.Name)
                and isinstance(item.value, ast.Constant)
                and isinstance(item.value.value, str)
            ]
            enums[node.name] = values

for name, values in sorted(enums.items()):
    print(f"{name} ({len(values)}): {', '.join(values)}")

assert len(enums) == 15
assert enums["HousekeepingKind"] == ["daily", "checkout"]
assert enums["HousekeepingSlot"] == ["morning", "day", "evening", "dnd"]
assert enums["HousekeepingStatus"] == ["planned", "done", "skipped"]

expected_tables = {
    "hotels", "rooms", "users", "bookings", "booking_events", "promos",
    "services", "service_orders", "housekeeping_tasks", "sessions", "email_tokens",
}
migration_paths = sorted((root / "backend/migrations/versions").glob("*.py"))
assert len(migration_paths) == 6
migration_tables = set()
checks = {}
for migration in migration_paths:
    upgrade_sql = migration.read_text(encoding="utf-8").split("\ndef downgrade")[0]
    migration_tables.update(re.findall(r'op\.create_table\(\s*"([^"]+)"', upgrade_sql))
    for sql, name in re.findall(
        r'CheckConstraint\(\s*"([^"]+)"\s*,\s*name="([^"]+)"', upgrade_sql
    ):
        if " IN (" in sql:
            checks[name] = sql
    for name, _table, sql in re.findall(
        r'create_check_constraint\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"',
        upgrade_sql,
    ):
        if " IN (" in sql:
            checks[name] = sql

print(f"\nCHECK-ограничений со списком значений IN: {len(checks)}")
for name, sql in sorted(checks.items()):
    print(f"  {name}: {sql}")

assert len(checks) == 14
assert checks["bookings_status_check"] == "status IN ('pending', 'confirmed', 'declined', 'cancelled')"
assert migration_tables == expected_tables, migration_tables ^ expected_tables
print(f"\nМиграций: {len(migration_paths)}; таблиц в upgrade-миграциях: {len(migration_tables)}")
print("Таблиц-справочников enum в миграциях нет")

puml = (root / "report/assets/diagrams/02_ie_logical.puml").read_text(encoding="utf-8")
entities = re.findall(r'^entity "([^"]+)" as (\w+)', puml, flags=re.M)
aliases = {alias for _, alias in entities}
assert aliases == expected_tables, aliases ^ expected_tables
assert "bookings ||--o{ housekeeping_tasks" in puml
assert "rooms ||--o{ housekeeping_tasks" in puml
assert "room_count" in (root / "backend/app/models.py").read_text(encoding="utf-8")
print(f"\nIE-сущностей: {len(entities)} — только бизнес-таблицы, справочников enum нет")
print("Связи: bookings ||--o{ housekeeping_tasks; rooms ||--o{ housekeeping_tasks")
print("SELF-CHECK OK")
