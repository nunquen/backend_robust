from src.app.utils import Singleton


class MySingletonClass(metaclass=Singleton):
    def __init__(self, value):
        self.value = value

    @classmethod
    def remove_instance(cls):
        Singleton.remove_instance(cls)


def test_single_instance():
    MySingletonClass.remove_instance()

    instance1 = MySingletonClass(10)
    instance2 = MySingletonClass(20)

    assert instance1 is instance2


def test_instance_retains_initial_value():
    MySingletonClass.remove_instance()

    instance1 = MySingletonClass(30)
    instance2 = MySingletonClass(40)

    assert instance1 is instance2
    assert instance1.value == 30
    assert instance2.value == 30


def test_singleton_persists_across_calls():
    MySingletonClass.remove_instance()

    instance1 = MySingletonClass(50)
    instance2 = MySingletonClass(60)

    assert instance1 is instance2
    assert instance1.value == 50


def test_different_classes():

    class AnotherSingletonClass(metaclass=Singleton):
        def __init__(self, value):
            self.value = value

    MySingletonClass.remove_instance()

    instance1 = MySingletonClass(100)
    instance2 = AnotherSingletonClass(200)

    assert instance1 is not instance2
    assert instance1.value == 100
    assert instance2.value == 200


def test_remove_instance():
    instance1 = MySingletonClass(10)

    Singleton.remove_instance(MySingletonClass)

    instance2 = MySingletonClass(20)

    assert instance1 is not instance2
    assert instance2.value == 20


def test_bypass_singleton():
    MySingletonClass.remove_instance()

    instance1 = MySingletonClass(10)
    instance2 = MySingletonClass(20, bypass_singleton=True)

    assert instance1 is not instance2
    assert instance2.value == 20


def test_bypass_singleton_no_effect_on_singleton_instance():
    MySingletonClass.remove_instance()

    instance1 = MySingletonClass(10)
    instance2 = MySingletonClass(20, bypass_singleton=True)
    instance3 = MySingletonClass(30)

    assert instance1 is instance3
    assert instance1.value == 10
