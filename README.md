# The Last Testament

**The Last Testament** — сюжетный мод для Terraria в жанре тёмного фэнтези и хоррора. Мир продолжает жить на останках погибших богов, а их сны всё ещё достигают живых.

Это первая рабочая основа вертикального среза на tModLoader 1.4.4. Код и внутренние идентификаторы — на английском; игровые строки локализуются на русский и английский.

## Состояние проекта

[Ближайшая цель «Первая ночь в роще» и GIF задников](docs/FIRST_NIGHT.md) · [Карта тестовых миров](docs/CURSED_GROVE_PLACEMENT.md) · [Походка v7](Assets/Previews/GroundedConcepts/GIF_v7/Acolyte_move_6x.gif)

[Просмотр анимаций рощи v6](Assets/Previews/GroundedConcepts/GIF_v6/README.md) · [Залежи, оружие и инструменты](docs/ORE_EQUIPMENT.md) · [Согласование графики](docs/ASSET_APPROVAL.md)

В текущей ветке дальность луча ограничена десятью блоками, Моль выпускает тройной веер от фитиля, а урон Сухокорня проверяется вдоль ветки. В сборке остаются статичные спрайты. Новые концепты экипировки и GIF хранятся отдельно от игрового содержимого.

- Проект переименован из старого эксперимента `Alternative Troubles`.
- Настроена сборка для стабильного tModLoader v2026.09.3.1 и .NET 8.
- Добавлены независимые типы урона Оккультиста и Призрака, модель ресурсов, конфигурация баланса и сохранение прогресса.
- Фазовый рывок Призрака расходует эфирность и даёт короткое окно уклонения. Клавишу можно переназначить. Сервер проверяет активацию, столкновения со стенами сохраняются.
- Добавлен детерминированный планировщик города для сна: одинаковый seed даёт одинаковую планировку; позже эти же данные сможет использовать доступный игровой подмир.
- Старые шутливые предметы и незавершённый пример босса удалены из активного мода. Исходный коммит остаётся в истории Git.
- Добавлены первые игровые AI трёх противников Проклятой рощи: Сухокорень, Свечная моль и Пустой паломник. Ночью они появляются внутри границ рощи. Если у мира нет рощи, сохраняется прежний спавн в лесу. [Команда и проверка генерации](docs/CURSED_GROVE_PLACEMENT.md).
- Добавлен временный ванильный лут: древесина, пепельный блок и каменный блок.
- Сборка с новыми противниками прошла. Запуск в Terraria и игровые сценарии ещё не проверялись.
- Художественные направления Исповедника и Серафима согласованы на уровне концепт-превью; финальные спрайты и листы анимаций будут пиксельными и проходят отдельное согласование.

См. [архитектуру](docs/ARCHITECTURE.md), [предложение по визуальному стилю](docs/ART_DIRECTION_PROPOSAL.md), [требования к анимации](docs/ANIMATION_DIRECTION.md), [исследование Subworld Library](docs/SUBWORLDS.md) и [статус проверок](docs/TESTING.md).

## Сборка

Установите стабильную версию tModLoader и .NET SDK 8. Проект загружает `tMLMod.targets` из папки tModLoader. Если Steam установлен в другом месте:

```powershell
dotnet build .\TheLastTestament.csproj -p:TML_INSTALL_PATH="D:\Games\Steam\steamapps\common\tModLoader"
```

## Локализация

Игровые строки находятся в `Localization/en-US_Mods.TheLastTestament.hjson` и `Localization/ru-RU_Mods.TheLastTestament.hjson`.

## Ветки и коммиты

Каждая функция разрабатывается в отдельной ветке. Сообщения коммитов — на русском. Текущая ветка основы: `feature/last-testament-foundation`.

---

**English:** The Last Testament is a narrative dark-fantasy and horror content mod for Terraria. The player is not a chosen savior; the mod reveals another layer of the world's history without rewriting Terraria lore. See the linked architecture, progression, lore, asset-pipeline, and testing notes for the current implementation status.
