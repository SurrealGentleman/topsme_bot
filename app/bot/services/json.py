import json

def open_json():
    try:
        with open('app/db/models/training.json', 'r', encoding='utf-8') as file:
            data = json.load(file)
        print("Файл успешно загружен!")
        print(f"Тип данных: {type(data)}")  # обычно dict или list
        return data
    except FileNotFoundError:
        print("Файл не найден!")
    except json.JSONDecodeError as e:
        print(f"Ошибка парсинга JSON: {e}")
    except Exception as e:
        print(f"Произошла ошибка: {e}")



def get_theory(block_id):
    training_blocks = open_json()
    theories = training_blocks[block_id]["theory"]
    print(theories)
    return theories




def load_training_block(block_id: int):
    training_blocks = open_json()
    """Возвращает данные блока обучения по ID"""
    block = training_blocks.get(block_id)

    if not block:
        return None, None, None

    text = block["text"]

    return text, block.get("media"), keyboard