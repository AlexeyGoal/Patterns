from Src.Core.abstract_observer import abstract_observer
from Src.Core.log_type import log_category, log_operation
from Src.Logics.entity_service import entity_service
from Src.Logics.logging_service import logging_service
from Src.Models.nomenclature_group_model import nomenclature_group_model
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.recipe_item_model import recipe_item_model
from Src.Models.recipe_model import recipe_model


class FakeStorage:
    """Минимальное хранилище для проверки наблюдателя очистки рецептов."""

    def __init__(self):
        self.storages = {}
        self.ranges = {}
        self.nomenclatures = {}
        self.groups = {}
        self.recipes = {}


class spy_observer(abstract_observer):
    """Сохраняет события журнала для проверки в тестах."""

    def __init__(self):
        self.events = []

    def update(self, event):
        self.events.append(event)


def make_nomenclature(name="Мука"):
    """Создает номенклатуру с минимальными обязательными связанными моделями."""

    group = nomenclature_group_model("Бакалея")
    unit = range_model("грамм", 1)
    return nomenclature_model(name, f"{name} полное наименование", group, unit)


def test_remove_items_by_name_removes_nested_positions():
    """Рекурсивно удаляет позиции с указанным наименованием из всех уровней рецепта."""

    unit = range_model("грамм", 1)

    semi_finished = recipe_item_model.create_semi_finished("Зажарка", 0, unit)
    semi_finished.add_item(recipe_item_model.create_ingredient("Мука", 100, unit))
    semi_finished.add_item(recipe_item_model.create_ingredient("Масло", 20, unit))

    sub_recipe = recipe_model("Соус", "Описание")
    sub_recipe.add_item(recipe_item_model.create_ingredient("Мука", 30, unit))

    recipe = recipe_model("Суп", "Описание")
    recipe.add_item(recipe_item_model.create_ingredient("Мука", 50, unit))
    recipe.add_item(semi_finished)
    recipe.add_sub_recipe(sub_recipe)

    removed = recipe.remove_items_by_name("Мука")

    assert removed == 3
    assert [item.name for item in recipe.items] == ["Зажарка"]
    assert [item.name for item in semi_finished.items] == ["Масло"]
    assert sub_recipe.items == []


def test_delete_nomenclature_cleans_recipes_and_logs_operation():
    """При удалении номенклатуры наблюдатель очищает рецепты и пишет событие в журнал."""

    storage = FakeStorage()
    nomenclature = make_nomenclature()
    storage.nomenclatures[nomenclature.id] = nomenclature

    unit = range_model("грамм", 1)
    recipe = recipe_model("Суп", "Описание")
    recipe.add_item(recipe_item_model.create_ingredient("Мука", 100, unit))
    recipe.add_item(recipe_item_model.create_ingredient("Соль", 5, unit))
    storage.recipes[recipe.id] = recipe

    logger = logging_service()
    spy = spy_observer()
    logger.attach(spy)

    try:
        service = entity_service(storage, logger)
        service.delete_entity("nomenclature", str(nomenclature.id))
    finally:
        logger.detach(spy)

    assert [item.name for item in recipe.items] == ["Соль"]
    assert str(nomenclature.id) not in [str(item.id) for item in storage.nomenclatures.values()]

    cleanup_events = [
        event for event in spy.events
        if event.source == "recipe_cleanup_observer"
    ]

    assert len(cleanup_events) == 1
    event = cleanup_events[0]
    assert event.category == log_category.CRUD.value
    assert event.operation == log_operation.DELETE.value
    assert event.entity_type == "recipe"
    assert event.details["nomenclature_name"] == "Мука"
    assert event.details["removed_count"] == 1
    assert event.details["recipes"][0]["id"] == str(recipe.id)
