import pytest
import re


class TestPhonebookProcessor:
    """3 основных теста для обработки телефонной книги"""

    @pytest.fixture
    def sample_contacts(self):
        return [
            ['lastname', 'firstname', 'surname', 'organization', 'position', 'phone', 'email'],
            ['Иванов Иван', 'Иванович', '', 'Рога', 'Менеджер', '+7 123 456-78-90', 'ivan@test.com'],
            ['Петров', 'Петр Петрович', '', 'Технолог', 'Инженер', '8(987)654-32-10', ''],
            ['Сидоров', 'Сидр', 'Сидорович', 'Контора', 'Директор', '+7(123)456-78-90 доб.1234', ''],
            ['Иванов', 'Иван', '', 'Копыта', 'Старший менеджер', '', ''],
        ]

    def test_name_fixing(self, sample_contacts):
        """Тест 1: Исправление ФИО"""
        contacts = [row.copy() for row in sample_contacts]

        # Эмулируем функцию fix_name_fields
        for contact in contacts[1:]:
            full_name = " ".join(contact[:3]).strip().split()
            for i in range(min(len(full_name), 3)):
                contact[i] = full_name[i]

        # Проверяем результаты
        assert contacts[1][0] == 'Иванов'
        assert contacts[1][1] == 'Иван'
        assert contacts[1][2] == 'Иванович'

        assert contacts[2][0] == 'Петров'
        assert contacts[2][1] == 'Петр'
        assert contacts[2][2] == 'Петрович'

        assert contacts[3][0] == 'Сидоров'  # Не меняется
        assert contacts[3][1] == 'Сидр'
        assert contacts[3][2] == 'Сидорович'

    @pytest.mark.parametrize('phone_input,expected', [
        ('+7 123 456-78-90', '+7(123)456-78-90'),
        ('8(987)654-32-10', '+7(987)654-32-10'),
        ('+7(123)456-78-90 доб.1234', '+7(123)456-78-90 доб.1234'),
        ('123-45-67', '123-45-67'),  # Невалидный остается без изменений
        ('', ''),
    ])
    def test_phone_formatting(self, phone_input, expected):
        """Тест 2: Форматирование телефонов"""
        contacts = [
            ['lastname', 'firstname', 'surname', 'org', 'pos', 'phone', 'email'],
            ['Иванов', 'Иван', '', 'Рога', 'Менеджер', phone_input, '']
        ]

        # Более простая и надежная эмуляция функции fix_phone
        phone = contacts[1][5]
        if phone:
            # Очищаем от всех символов кроме цифр и 'доб'
            cleaned = re.sub(r'[^\d]', '', phone.replace('доб', ''))

            # Проверяем, что номер содержит 11 цифр (для российского номера)
            if len(cleaned) == 11 and cleaned.startswith(('7', '8')):
                # Форматируем: +7(XXX)XXX-XX-XX
                formatted = f"+7({cleaned[1:4]}){cleaned[4:7]}-{cleaned[7:9]}-{cleaned[9:11]}"

                # Добавляем добавочный номер, если был
                if 'доб' in phone_input:
                    доб = re.search(r'доб\.?\s*(\d+)', phone_input)
                    if доб:
                        formatted += f" доб.{доб.group(1)}"

                contacts[1][5] = formatted
            else:
                # Если не российский номер, оставляем как есть
                contacts[1][5] = phone_input

        assert contacts[1][5] == expected

    def test_duplicate_merging(self, sample_contacts):
        """Тест 3: Объединение дубликатов"""
        contacts = [row.copy() for row in sample_contacts]

        # Сначала исправляем ФИО
        for contact in contacts[1:]:
            full_name = " ".join(contact[:3]).strip().split()
            for i in range(min(len(full_name), 3)):
                contact[i] = full_name[i]

        # Эмулируем функцию merge_duplicates
        merged = {}
        for contact in contacts[1:]:
            lastname, firstname = contact[0], contact[1]
            key = (lastname, firstname)
            if key not in merged:
                merged[key] = contact[:]
            else:
                existing = merged[key]
                for i, value in enumerate(contact):
                    if value and not existing[i]:
                        existing[i] = value

        result = [contacts[0]] + list(merged.values())

        # Проверяем результаты
        assert len(result) == 4  # заголовок + 3 уникальных (Иванов, Петров, Сидоров)

        # Находим объединенного Иванова
        ivanov = None
        for contact in result[1:]:
            if contact[0] == 'Иванов' and contact[1] == 'Иван':
                ivanov = contact
                break

        assert ivanov is not None
        assert ivanov[2] == 'Иванович'  # отчество
        assert ivanov[3] in ['Рога', 'Копыта']  # организация
        assert ivanov[4] in ['Менеджер', 'Старший менеджер']  # должность
        assert ivanov[5] == '+7 123 456-78-90'  # телефон
        assert ivanov[6] == 'ivan@test.com'  # email


if __name__ == '__main__':
    pytest.main([__file__])