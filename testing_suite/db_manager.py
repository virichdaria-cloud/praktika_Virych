import sqlite3

def setup_db(db_name="practice.db"):
    """Создает таблицы базы данных, если они не существуют, с ограничениями целостности."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Таблица клиентов
    cursor.execute('''CREATE TABLE IF NOT EXISTS clients (
                        client_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        address TEXT,
                        phone TEXT NOT NULL)''')
                        
    # Таблица услуг
    cursor.execute('''CREATE TABLE IF NOT EXISTS services (
                        service_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        description TEXT NOT NULL,
                        price_per_unit REAL NOT NULL CHECK(price_per_unit >= 0))''')
                        
    # Таблица счетов (invoices)
    cursor.execute('''CREATE TABLE IF NOT EXISTS invoices (
                        invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        client_id INTEGER NOT NULL,
                        service_id INTEGER NOT NULL,
                        invoice_date DATE NOT NULL,
                        quantity INTEGER NOT NULL CHECK(quantity > 0),
                        total_amount REAL NOT NULL,
                        FOREIGN KEY (client_id) REFERENCES clients(client_id) ON DELETE CASCADE,
                        FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE RESTRICT)''')
    conn.commit()
    return conn

def add_client(conn, name, address, phone):
    cursor = conn.cursor()
    cursor.execute("INSERT INTO clients (name, address, phone) VALUES (?, ?, ?)", (name, address, phone))
    conn.commit()
    return cursor.lastrowid

def add_service(conn, description, price):
    cursor = conn.cursor()
    cursor.execute("INSERT INTO services (description, price_per_unit) VALUES (?, ?)", (description, price))
    conn.commit()
    return cursor.lastrowid

def create_invoice(conn, client_id, service_id, date, quantity):
    """Создает счет, рассчитывая итоговую стоимость с учетом ПДВ 20%."""
    cursor = conn.cursor()
    cursor.execute("SELECT price_per_unit FROM services WHERE service_id=?", (service_id,))
    res = cursor.fetchone()
    if not res:
        raise ValueError("Услуга не найдена")
    
    price = res[0]
    total = price * quantity * 1.20 # + 20% ПДВ (НДС)
    
    cursor.execute("INSERT INTO invoices (client_id, service_id, invoice_date, quantity, total_amount) VALUES (?, ?, ?, ?, ?)",
                   (client_id, service_id, date, quantity, total))
    conn.commit()
    return cursor.lastrowid

def get_invoice_data(conn, invoice_id):
    """Возвращает объединенные данные для подстановки в шаблон."""
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.invoice_id, c.name, s.description, i.quantity, s.price_per_unit, i.total_amount, i.invoice_date
        FROM invoices i
        JOIN clients c ON i.client_id = c.client_id
        JOIN services s ON i.service_id = s.service_id
        WHERE i.invoice_id = ?
    ''', (invoice_id,))
    res = cursor.fetchone()
    if not res:
        raise ValueError("Рахунок не знайдено")
        
    return {
        "INVOICE_ID": res[0],
        "CLIENT_NAME": res[1],
        "SERVICE_DESC": res[2],
        "QTY": res[3],
        "PRICE": res[4],
        "TOTAL_PRICE": res[5],
        "DATE": res[6]
    }
