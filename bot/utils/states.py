from aiogram.fsm.state import State, StatesGroup

class UserStates(StatesGroup):
    SELECT_LANGUAGE = State()
    MAIN_MENU = State()

class PaymentStates(StatesGroup):
    CHOOSING_PLAN = State()
    WAITING_SCREENSHOT = State()
    WAITING_EMAIL = State()

class AdminStates(StatesGroup):
    DASHBOARD = State()
    MANAGING_MENUS = State()
    REPLYING_TO_USER = State()
