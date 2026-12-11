# GitHub Issues

## #1 Настроить Ruff, pre-commit хук и CI
**Цель:** автоматический Quality Gate. **Критерии:** `pyproject.toml` с правилами E,F,I,UP,B,SIM,C90;
`scripts/pre-commit` + `install_hooks.sh`; workflow CI. Ветка `chore/1-ruff-precommit`.

## #2 Устранить God-модуль, дублирование и магические числа
**Цель:** разбить `legacy_delivery.py` на слои, заменить `if/elif` на Strategy/словари, убрать `log=[]`,
голый `except`, `open()` без `with`. Ветка `refactor/2-decompose-god-module`.

## #3 Покрыть бизнес-логику тестами
**Цель:** ≥ 8 pytest-тестов: позитивные, граничные, ошибки + регрессия относительно v1.
Ветка `test/3-pytest-coverage`.

## #4 README с таблицей метрик «Было / Стало»
Ветка `docs/4-readme-metrics`.

## Создание через GitHub CLI
```bash
gh issue create --title "Настроить Ruff, pre-commit хук и CI" --body-file <(sed -n '/^## #1/,/^## #2/p' docs/ISSUES.md)
gh issue create --title "Устранить God-модуль, дублирование и магические числа" --body "См. docs/ISSUES.md #2"
gh issue create --title "Покрыть бизнес-логику тестами" --body "См. docs/ISSUES.md #3"
gh issue create --title "README с таблицей метрик" --body "См. docs/ISSUES.md #4"
git remote add origin git@github.com:<you>/delivery-refactoring.git
git push -u origin main --tags && git push origin --all
```
Затем открыть PR для каждой ветки (`gh pr create --fill`) — или воспользоваться уже готовой историей merge-коммитов.
