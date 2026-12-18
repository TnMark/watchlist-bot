from aiogram.fsm.state import State, StatesGroup


class AddItem(StatesGroup):
    title = State()
    photo = State()
    status = State()
    season = State()
    info = State()


class EditItem(StatesGroup):
    title = State()
    season = State()
    info = State()
