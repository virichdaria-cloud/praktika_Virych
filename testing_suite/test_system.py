import os
import sqlite3
from db_manager import setup_db, add_client, add_service, create_invoice, get_invoice_data
from document_generator import generate_document

def run_tests():
    print("=== ЗАПУСК ТЕСТУВАННЯ СИСТЕМИ ===\n")
    
    db_file = "test_practice.db"
    if os.path.exists(db_file):
        os.remove(db_file)
        
    conn = setup_db(db_file)
    
    # Тест 1
    try:
        client_id = add_client(conn, 'ТОВ "Вектор"', 'м. Київ', '+380441234567')
        service_id = add_service(conn, 'Розробка ПЗ', 1500.00)
        invoice_id = create_invoice(conn, client_id, service_id, '2026-03-25', 10)
        
        data = get_invoice_data(conn, invoice_id)
        generate_document("template.docx", f"invoice_{invoice_id}.docx", data)
        print("[PASS] Тест 1: Валідні дані оброблено успішно. Документ створено.")
    except Exception as e:
        print(f"[FAIL] Тест 1: Помилка {e}")

    # Тест 2
    try:
        get_invoice_data(conn, 999)
        print("[FAIL] Тест 2: Очікувалась помилка 'Рахунок не знайдено'.")
    except ValueError as e:
        print(f"[PASS] Тест 2: Виняток коректно перехоплено ({e}).")

    # Тест 3
    try:
        create_invoice(conn, client_id, service_id, '2026-03-26', -5)
        print("[FAIL] Тест 3: Очікувалась помилка бази даних (CHECK constraint).")
    except sqlite3.IntegrityError as e:
        print(f"[PASS] Тест 3: Обмеження БД (CHECK) спрацювало ({e}).")

    # Тест 4
    try:
        generate_document("missing_template.docx", "out.docx", data)
        print("[FAIL] Тест 4: Очікувалась помилка відсутнього шаблону.")
    except FileNotFoundError as e:
        print(f"[PASS] Тест 4: Виняток відсутності файлу перехоплено ({e}).")

    conn.close()
    print("\n=== ТЕСТУВАННЯ ЗАВЕРШЕНО ===")

if __name__ == "__main__":
    run_tests()
