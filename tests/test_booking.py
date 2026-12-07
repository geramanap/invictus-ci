import pytest

from invictus.booking import AlreadyBooked, ClassFull, ClassNotFound, Schedule


@pytest.fixture
def schedule():
    return Schedule({1: 2, 2: 15})


def test_book_reduces_seats(schedule):
    schedule.book("a", 1)
    assert schedule.seats_left(1) == 1


def test_capacity_limit(schedule):
    schedule.book("a", 1)
    schedule.book("b", 1)
    with pytest.raises(ClassFull):
        schedule.book("c", 1)


def test_double_booking_rejected(schedule):
    schedule.book("a", 2)
    with pytest.raises(AlreadyBooked):
        schedule.book("a", 2)


def test_unknown_class(schedule):
    with pytest.raises(ClassNotFound):
        schedule.book("a", 99)


def test_cancel_frees_seat(schedule):
    schedule.book("a", 1)
    assert schedule.cancel("a", 1) is True
    assert schedule.seats_left(1) == 2


def test_cancel_without_booking(schedule):
    assert schedule.cancel("a", 1) is False


def test_cancel_unknown_class(schedule):
    with pytest.raises(ClassNotFound):
        schedule.cancel("a", 99)
