from difflib import SequenceMatcher
import os

DATA_FOLDER = "data"

def similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()

def get_user_file(user_id):
    return os.path.join(DATA_FOLDER, f"{user_id}.txt")

def load_user_data(user_id):
    file_path = get_user_file(user_id)

    if not os.path.exists(file_path):
        return []

    with open(file_path, "r") as f:
        return f.readlines()

def save_user_data(user_id, text):
    os.makedirs(DATA_FOLDER, exist_ok=True)
    file_path = get_user_file(user_id)

    with open(file_path, "a") as f:
        f.write(text + "\n")

def get_similar(user_input, user_id):
    data = load_user_data(user_id)

    if not data:
        return ""

    scores = [(t, similarity(user_input, t)) for t in data]
    scores.sort(key=lambda x: x[1], reverse=True)

    top_matches = [x[0] for x in scores[:2]]
    return "\n".join(top_matches)