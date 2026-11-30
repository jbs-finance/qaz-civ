# qaz-civ

Казахстан как карта пошаговой стратегии на реальных открытых данных. Основано на usaciv Андрея Карпатого (karpathy.ai/usaciv), лицензия MIT.

Публикация: https://jbs.finance/qaz-civ/ (после фазы 7).

- План работы и правила для исполнителей: `docs/SUPERPROMPT.md`.
- Эталон без изменений: `upstream/usaciv-source.zip` и распакованный `upstream/usaciv/` (тег `usaciv-upstream-52b3b2c`).
- Решения: `DECISIONS.md`. Состояние работы: `HANDOVER.md`.

Запуск эталона:

```bash
cd upstream/usaciv && uv run python -m pipeline serve
```
