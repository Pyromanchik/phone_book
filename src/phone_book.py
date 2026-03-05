from pprint import pprint
import csv
import re

with open("../phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)


# Объединение ФИО
def fix_name_fields():
    for contact in contacts_list[1:]:  # Пропускаем заголовок
        full_name = " ".join(contact[:3]).strip().split()  # Объединяем первые три поля и разбиваем по пробелам
        # Заполняем поля: фамилия, имя, отчество
        for i in range(len(full_name)):
            contact[i] = full_name[i]
        # Остальные поля (если остались пустыми) оставляем как есть


# Форматирование телефонных номеров
def fix_phone():
    pattern = r"[^0-9]"
    replacement = r""
    ext_pattern = r"(\+7|8)?\s*\(?(\d{3})\)?\s*-?(\d{3})-?(\d{2})-?(\d{2})(\s*)?(доб\.?)?\s*(\d+)?"
    for contact in contacts_list[1:]:
        phone = contact[5]
        if phone:
            cleaned = re.sub(pattern, replacement, phone)
            formatted = re.sub(ext_pattern, r"+7(\2)\3-\4-\5 \7\8", cleaned).strip()
            formatted = re.sub(r"\s+доб\.\s*", r" доб.", formatted)
            contact[5] = formatted


# Объединение дубликатов по ФИ
def merge_duplicates():
    merged = {}
    for contact in contacts_list[1:]:
        lastname, firstname = contact[0], contact[1]
        key = (lastname, firstname)
        if key not in merged:
            merged[key] = contact[:]
        else:
            # Объединяем данные
            existing = merged[key]
            for i, value in enumerate(contact):
                if value and not existing[i]:
                    existing[i] = value
    # Возвращаем список с заголовком
    return [contacts_list[0]] + list(merged.values())


# Выполняем преобразования
fix_name_fields()
fix_phone()
contacts_list = merge_duplicates()

# Сохраняем результат
with open("../phonebook.csv", "w", encoding="utf-8") as f:
    datawriter = csv.writer(f)
    datawriter.writerows(contacts_list)

pprint(contacts_list)
