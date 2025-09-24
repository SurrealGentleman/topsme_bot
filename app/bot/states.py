from aiogram.dispatcher.filters.state import State, StatesGroup

class Registration(StatesGroup):
    waiting_for_email = State()
    waiting_for_comment = State()

class TrainingState(StatesGroup):
    block = State()
    theory_step = State()
    question_step = State()