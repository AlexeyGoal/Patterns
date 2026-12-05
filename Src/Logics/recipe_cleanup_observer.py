from Src.Core.abstract_observer import abstract_observer
from Src.Core.log_type import log_category, log_operation, log_status
from Src.Dtos.entity_event_dto import entity_event_dto
from Src.Dtos.log_event_dto import log_event_dto
from Src.Logics.entity_store import entity_store
from Src.Logics.logging_service import logging_service


"""
Наблюдатель, очищающий состав рецептов при удалении номенклатуры.
"""
class recipe_cleanup_observer(abstract_observer):

    """Конструктор наблюдателя"""
    def __init__(
        self,
        store: entity_store,
        logger: logging_service = None,
    ) -> None:

        self.__store = store
        self.__logger = logger if logger is not None else logging_service()


    """Обработать событие удаления номенклатуры"""
    def update(self, event: object) -> None:

        if not isinstance(event, entity_event_dto):
            return

        if event.operation != self.__operation_value(log_operation.DELETE):
            return

        if event.entity_type != "nomenclature":
            return

        self.__cleanup(event.entity)


    """Удалить номенклатуру из состава всех рецептов и записать событие в журнал"""
    def __cleanup(self, nomenclature) -> None:

        affected = []
        removed_count = 0

        for recipe in self.__store.values("recipe"):

            removed = recipe.remove_items_by_name(nomenclature.name)

            if removed == 0:
                continue

            removed_count += removed
            affected.append({
                "id": str(recipe.id),
                "name": recipe.name,
                "removed_items": removed,
            })

        self.__log(nomenclature, removed_count, affected)


    """Записать результат очистки рецептов в журнал аудита"""
    def __log(self, nomenclature, removed_count: int, affected: list[dict]) -> None:

        try:
            event = log_event_dto(
                category=log_category.CRUD,
                operation=log_operation.DELETE,
                status=log_status.SUCCESS,
                entity_type="recipe",
                message=(
                    f"Номенклатура '{nomenclature.name}' удалена из состава "
                    f"рецептов: {removed_count}"
                    if removed_count > 0
                    else f"Номенклатура '{nomenclature.name}' не найдена в составе рецептов"
                ),
                details={
                    "nomenclature_id": str(nomenclature.id),
                    "nomenclature_name": nomenclature.name,
                    "removed_count": removed_count,
                    "recipes": affected,
                },
                source="recipe_cleanup_observer",
            )
            self.__logger.log(event)
        except Exception:
        
            pass


    """Привести операцию журнала к строковому значению"""
    @staticmethod
    def __operation_value(operation: object) -> str:

        return str(getattr(operation, "value", operation) or "").strip().upper()


RecipeCleanupObserver = recipe_cleanup_observer
