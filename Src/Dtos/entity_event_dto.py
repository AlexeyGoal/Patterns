from Src.Core.entity import entity


"""
Событие изменения доменной сущности для шаблона «Наблюдатель».
"""
class entity_event_dto:

    """Конструктор события"""
    def __init__(
        self,
        operation: object,
        entity_type: str,
        item: entity,
        source: str = "",
    ) -> None:

        if not isinstance(item, entity):
            raise TypeError("Ожидалась доменная сущность")

        self.__operation = self.__enum_value(operation)
        self.__entity_type = str(entity_type or "").strip().lower()
        self.__entity = item
        self.__source = str(source or "").strip()


    """Выполненная операция (CREATE, UPDATE, DELETE)"""
    @property
    def operation(self) -> str:
        return self.__operation


    """Тип доменной сущности, с которой произошло событие"""
    @property
    def entity_type(self) -> str:
        return self.__entity_type


    """Доменная сущность, с которой произошло событие"""
    @property
    def entity(self) -> entity:
        return self.__entity


    """Источник события"""
    @property
    def source(self) -> str:
        return self.__source


    """Привести значение перечисления к строке"""
    @staticmethod
    def __enum_value(value: object) -> str:

        enum_value = getattr(value, "value", value)
        return str(enum_value or "").strip().upper()


EntityEventDto = entity_event_dto
