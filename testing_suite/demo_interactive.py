import os
import sqlite3
from db_manager import setup_db, add_client, add_service, create_invoice, get_invoice_data
from document_generator import generate_document

def seed_data(conn):
    """Попередньо заповнює базу даних великою кількістю даних."""
    cursor = conn.cursor()
    cursor.execute("SELECT count(*) FROM clients")
    if cursor.fetchone()[0] == 0:
        # Клієнти (10+)
        clients = [
            ('ТОВ "Спектр-Плюс"', 'м. Дніпро, пр. Свободи 12', '+380671112233'),
            ('ПП "Авангард"', 'м. Київ, вул. Польова 5', '+380445554433'),
            ('IT-Solutions Ltd', 'м. Львів, вул. Наукова 7', '+380321002030'),
            ('ФОП Іваненко О.М.', 'м. Одеса, вул. Морська 44', '+380639998877'),
            ('ТОВ "Медіа Груп"', 'м. Київ, вул. Хрещатик 22', '+380442223344'),
            ('ПрАТ "ЕнергоБуд"', 'м. Харків, вул. Сумська 105', '+380577006050'),
            ('ФОП Петренко В.В.', 'м. Житомир, вул. Перемоги 3', '+380931234567'),
            ('ТОВ "Логістик-Юг"', 'м. Миколаїв, вул. Заводська 1', '+380512445566'),
            ('ПП "Дизайн-Студія"', 'м. Вінниця, вул. Соборна 45', '+380685556677'),
            ('ТОВ "Глобал Маркет"', 'м. Полтава, вул. Європейська 12', '+380532112233')
        ]
        for c in clients:
            add_client(conn, *c)
        
        # Послуги (10+)
        services = [
            ('Технічний аудит IT-інфраструктури', 5000.00),
            ('Розробка веб-сайту (Landing Page)', 12000.00),
            ('Налаштування серверного обладнання', 3500.00),
            ('Консультація з кібербезпеки (1 год)', 1500.00),
            ('Місячна технічна підтримка', 8000.00),
            ('SEO-оптимізація корпоративного сайту', 6500.00),
            ('Налаштування контекстної реклами Google Ads', 4000.00),
            ('Написання технічного завдання (ТЗ)', 2500.00),
            ('Проведення навчального вебінару', 3000.00),
            ('Встановлення та налаштування ПЗ', 1200.00),
            ('Ремонт комп’ютерної техніки (год)', 800.00)
        ]
        for s in services:
            add_service(conn, *s)
        
        # Початкові рахунки для історії
        initial_invoices = [
            (1, 1, '2026-03-10', 1),
            (2, 4, '2026-03-15', 2),
            (3, 5, '2026-03-20', 10),
            (5, 2, '2026-03-25', 1)
        ]
        for inv in initial_invoices:
            create_invoice(conn, *inv)
            
        conn.commit()

def show_menu():
    print("\n" + "="*45)
    print("   СИСТЕМА УПРАВЛІННЯ РАХУНКАМИ")
    print("="*45)
    print("1. ➕ Створити новий рахунок (Word)")
    print("2. 👥 Переглянути список клієнтів")
    print("3. 🛠️ Переглянути прайс-лист послуг")
    print("4. 📋 Переглянути історію рахунків у БД")
    print("0. ❌ Вихід")
    print("-" * 45)

def list_clients(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT client_id, name, phone FROM clients")
    rows = cursor.fetchall()
    print("\n--- СПИСОК КЛІЄНТІВ ---")
    for r in rows:
        print(f"ID: {r[0]} | {r[1]} ({r[2]})")
    return rows

def list_services(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT service_id, description, price_per_unit FROM services")
    rows = cursor.fetchall()
    print("\n--- ПРАЙС-ЛИСТ ПОСЛУГ ---")
    for r in rows:
        print(f"ID: {r[0]} | {r[1]} - {r[2]} грн")
    return rows

def list_invoices(conn):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.invoice_id, c.name, i.total_amount, i.invoice_date 
        FROM invoices i JOIN clients c ON i.client_id = c.client_id
    ''')
    rows = cursor.fetchall()
    print("\n--- ІСТОРІЯ РАХУНКІВ У БАЗІ ---")
    if not rows:
        print("Історія порожня.")
    for r in rows:
        print(f"№{r[0]} | Клієнт: {r[1]} | Сума: {r[2]} грн | Дата: {r[3]}")

def create_new_invoice_flow(conn):
    clients = list_clients(conn)
    try:
        c_id = int(input("\nВиберіть ID клієнта: "))
        services = list_services(conn)
        s_id = int(input("\nВиберіть ID послуги: "))
        qty = int(input("Введіть кількість одиниць: "))
        date = input("Введіть дату (рррр-мм-дд) [Enter для сьогодні]: ")
        if not date: date = "2026-04-05"

        invoice_id = create_invoice(conn, c_id, s_id, date, qty)
        print(f"\n✅ Рахунок №{invoice_id} збережено в БД.")

        data = get_invoice_data(conn, invoice_id)
        output_file = f"invoice_{invoice_id}.docx"
        generate_document("template.docx", output_file, data)
        print(f"✨ Word-документ '{output_file}' успішно згенеровано!")
        print(f"💰 Сума до сплати: {data['TOTAL_PRICE']} грн (з ПДВ 20%)")
    except Exception as e:
        print(f"❌ Помилка: {e}")

def main():
    db_file = "practice_system.db"
    conn = setup_db(db_file)
    seed_data(conn)
    
    while True:
        show_menu()
        choice = input("Ваш вибір: ")
        
        if choice == '1':
            create_new_invoice_flow(conn)
        elif choice == '2':
            list_clients(conn)
        elif choice == '3':
            list_services(conn)
        elif choice == '4':
            list_invoices(conn)
        elif choice == '0':
            print("Вихід... Вдалого дня!")
            break
        else:
            print("Невірний вибір, спробуйте ще раз.")
    
    conn.close()

if __name__ == "__main__":
    main()
