"""Запись на групповые занятия с ограничением числа мест."""


class BookingError(Exception):
    """Базовая ошибка записи."""


class ClassNotFound(BookingError):
    """Занятие не существует."""


class AlreadyBooked(BookingError):
    """Участник уже записан."""


class ClassFull(BookingError):
    """Свободных мест нет."""


class Schedule:
    """Расписание занятий: {id: вместимость}."""

    def __init__(self, capacities):
        self._capacity = dict(capacities)
        self._booked = {cid: set() for cid in capacities}

    def seats_left(self, class_id):
        """Сколько мест осталось."""
        if class_id not in self._capacity:
            raise ClassNotFound(class_id)
        return self._capacity[class_id] - len(self._booked[class_id])

    def book(self, user, class_id):
        """Записать участника на занятие."""
        if self.seats_left(class_id) <= 0:
            raise ClassFull(class_id)
        if user in self._booked[class_id]:
            raise AlreadyBooked(user)
        self._booked[class_id].add(user)

    def cancel(self, user, class_id):
        """Отменить запись; вернуть True, если запись была."""
        if class_id not in self._booked:
            raise ClassNotFound(class_id)
        if user in self._booked[class_id]:
            self._booked[class_id].remove(user)
            return True
        return False
