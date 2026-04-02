import sqlite3


def seed_database(conn: sqlite3.Connection):
    conn.executescript("""
        CREATE TABLE departments (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            budget REAL
        );

        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department_id INTEGER REFERENCES departments(id),
            manager_id INTEGER REFERENCES employees(id),
            salary REAL NOT NULL,
            hire_date TEXT NOT NULL,
            title TEXT
        );

        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            employee_id INTEGER REFERENCES employees(id),
            product_id INTEGER REFERENCES products(id),
            quantity INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT DEFAULT 'completed'
        );

        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT,
            city TEXT
        );

        CREATE TABLE customer_orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER REFERENCES customers(id),
            product_id INTEGER REFERENCES products(id),
            amount REAL NOT NULL,
            order_date TEXT NOT NULL
        );

        -- Departments
        INSERT INTO departments VALUES (1, 'Engineering', 500000);
        INSERT INTO departments VALUES (2, 'Marketing', 200000);
        INSERT INTO departments VALUES (3, 'Sales', 300000);
        INSERT INTO departments VALUES (4, 'HR', 150000);
        INSERT INTO departments VALUES (5, 'Finance', 250000);

        -- Employees (manager_id creates hierarchy)
        INSERT INTO employees VALUES (1, 'Alice Johnson', 1, NULL, 120000, '2019-03-15', 'VP of Engineering');
        INSERT INTO employees VALUES (2, 'Bob Smith', 1, 1, 95000, '2020-07-01', 'Senior Engineer');
        INSERT INTO employees VALUES (3, 'Carol Williams', 1, 1, 90000, '2020-09-10', 'Senior Engineer');
        INSERT INTO employees VALUES (4, 'David Brown', 1, 2, 75000, '2021-01-20', 'Engineer');
        INSERT INTO employees VALUES (5, 'Eve Davis', 1, 2, 72000, '2021-06-15', 'Engineer');
        INSERT INTO employees VALUES (6, 'Frank Miller', 2, NULL, 110000, '2019-05-01', 'VP of Marketing');
        INSERT INTO employees VALUES (7, 'Grace Wilson', 2, 6, 85000, '2020-11-15', 'Marketing Manager');
        INSERT INTO employees VALUES (8, 'Henry Taylor', 2, 6, 65000, '2022-02-01', 'Marketing Analyst');
        INSERT INTO employees VALUES (9, 'Ivy Anderson', 3, NULL, 105000, '2019-08-20', 'VP of Sales');
        INSERT INTO employees VALUES (10, 'Jack Thomas', 3, 9, 80000, '2020-04-10', 'Sales Manager');
        INSERT INTO employees VALUES (11, 'Karen Martinez', 3, 10, 60000, '2021-09-01', 'Sales Rep');
        INSERT INTO employees VALUES (12, 'Leo Garcia', 3, 10, 58000, '2022-01-15', 'Sales Rep');
        INSERT INTO employees VALUES (13, 'Mia Robinson', 4, NULL, 95000, '2019-11-01', 'VP of HR');
        INSERT INTO employees VALUES (14, 'Noah Clark', 4, 13, 70000, '2021-03-20', 'HR Specialist');
        INSERT INTO employees VALUES (15, 'Olivia Lewis', 5, NULL, 115000, '2019-06-10', 'VP of Finance');
        INSERT INTO employees VALUES (16, 'Peter Hall', 5, 15, 88000, '2020-08-25', 'Senior Accountant');
        INSERT INTO employees VALUES (17, 'Quinn Young', 5, 15, 72000, '2021-12-01', 'Accountant');
        INSERT INTO employees VALUES (18, 'Rachel King', 1, 3, 68000, '2022-05-10', 'Junior Engineer');
        INSERT INTO employees VALUES (19, 'Sam Wright', 2, 7, 55000, '2023-01-15', 'Marketing Intern');
        INSERT INTO employees VALUES (20, 'Tina Scott', 3, 10, 62000, '2022-08-01', 'Sales Rep');

        -- Products
        INSERT INTO products VALUES (1, 'Laptop Pro', 'Electronics', 1299.99, 45);
        INSERT INTO products VALUES (2, 'Wireless Mouse', 'Electronics', 29.99, 200);
        INSERT INTO products VALUES (3, 'Mechanical Keyboard', 'Electronics', 149.99, 80);
        INSERT INTO products VALUES (4, 'Monitor 27"', 'Electronics', 449.99, 30);
        INSERT INTO products VALUES (5, 'USB-C Hub', 'Electronics', 59.99, 150);
        INSERT INTO products VALUES (6, 'Standing Desk', 'Furniture', 599.99, 20);
        INSERT INTO products VALUES (7, 'Office Chair', 'Furniture', 399.99, 25);
        INSERT INTO products VALUES (8, 'Desk Lamp', 'Furniture', 49.99, 100);
        INSERT INTO products VALUES (9, 'Notebook Pack', 'Supplies', 12.99, 500);
        INSERT INTO products VALUES (10, 'Pen Set', 'Supplies', 8.99, 300);
        INSERT INTO products VALUES (11, 'Whiteboard', 'Supplies', 79.99, 40);
        INSERT INTO products VALUES (12, 'Webcam HD', 'Electronics', 89.99, 60);
        INSERT INTO products VALUES (13, 'Headphones', 'Electronics', 199.99, 55);
        INSERT INTO products VALUES (14, 'Cable Organizer', 'Supplies', 15.99, 200);
        INSERT INTO products VALUES (15, 'Ergonomic Wrist Rest', 'Furniture', 24.99, 120);

        -- Orders (with intentional date gaps for gaps-and-islands)
        INSERT INTO orders VALUES (1, 2, 1, 1, '2024-01-05', 'completed');
        INSERT INTO orders VALUES (2, 4, 2, 3, '2024-01-05', 'completed');
        INSERT INTO orders VALUES (3, 7, 6, 1, '2024-01-08', 'completed');
        INSERT INTO orders VALUES (4, 10, 9, 10, '2024-01-08', 'completed');
        INSERT INTO orders VALUES (5, 2, 3, 1, '2024-01-10', 'completed');
        INSERT INTO orders VALUES (6, 11, 10, 5, '2024-01-10', 'pending');
        INSERT INTO orders VALUES (7, 5, 13, 2, '2024-01-12', 'completed');
        INSERT INTO orders VALUES (8, 8, 8, 3, '2024-01-15', 'completed');
        INSERT INTO orders VALUES (9, 3, 4, 1, '2024-01-15', 'completed');
        INSERT INTO orders VALUES (10, 16, 11, 2, '2024-01-18', 'cancelled');
        INSERT INTO orders VALUES (11, 2, 5, 2, '2024-01-20', 'completed');
        INSERT INTO orders VALUES (12, 14, 7, 1, '2024-01-20', 'completed');
        INSERT INTO orders VALUES (13, 9, 1, 1, '2024-01-22', 'completed');
        INSERT INTO orders VALUES (14, 12, 2, 5, '2024-01-25', 'completed');
        INSERT INTO orders VALUES (15, 7, 12, 1, '2024-01-25', 'pending');
        INSERT INTO orders VALUES (16, 4, 14, 10, '2024-01-28', 'completed');
        INSERT INTO orders VALUES (17, 10, 15, 3, '2024-01-28', 'completed');
        INSERT INTO orders VALUES (18, 2, 13, 1, '2024-02-01', 'completed');
        INSERT INTO orders VALUES (19, 6, 6, 1, '2024-02-01', 'cancelled');
        INSERT INTO orders VALUES (20, 3, 2, 2, '2024-02-05', 'completed');
        INSERT INTO orders VALUES (21, 11, 9, 20, '2024-02-05', 'completed');
        INSERT INTO orders VALUES (22, 5, 3, 1, '2024-02-08', 'completed');
        INSERT INTO orders VALUES (23, 8, 10, 10, '2024-02-08', 'completed');
        INSERT INTO orders VALUES (24, 17, 11, 1, '2024-02-12', 'completed');
        INSERT INTO orders VALUES (25, 2, 4, 1, '2024-02-12', 'pending');
        INSERT INTO orders VALUES (26, 10, 1, 2, '2024-02-15', 'completed');
        INSERT INTO orders VALUES (27, 14, 8, 2, '2024-02-15', 'completed');
        INSERT INTO orders VALUES (28, 7, 5, 4, '2024-02-18', 'completed');
        INSERT INTO orders VALUES (29, 4, 12, 1, '2024-02-20', 'completed');
        INSERT INTO orders VALUES (30, 9, 7, 1, '2024-02-20', 'completed');
        INSERT INTO orders VALUES (31, 12, 14, 8, '2024-02-22', 'completed');
        INSERT INTO orders VALUES (32, 2, 2, 1, '2024-02-25', 'completed');
        INSERT INTO orders VALUES (33, 3, 15, 5, '2024-02-25', 'completed');
        INSERT INTO orders VALUES (34, 16, 9, 15, '2024-02-28', 'completed');
        INSERT INTO orders VALUES (35, 5, 1, 1, '2024-03-01', 'completed');
        INSERT INTO orders VALUES (36, 11, 3, 2, '2024-03-01', 'cancelled');
        INSERT INTO orders VALUES (37, 8, 13, 1, '2024-03-05', 'completed');
        INSERT INTO orders VALUES (38, 10, 6, 1, '2024-03-05', 'completed');
        INSERT INTO orders VALUES (39, 2, 8, 1, '2024-03-08', 'completed');
        INSERT INTO orders VALUES (40, 7, 11, 1, '2024-03-10', 'completed');
        INSERT INTO orders VALUES (41, 14, 2, 2, '2024-03-12', 'completed');
        INSERT INTO orders VALUES (42, 4, 5, 3, '2024-03-15', 'completed');
        INSERT INTO orders VALUES (43, 9, 13, 2, '2024-03-15', 'pending');
        INSERT INTO orders VALUES (44, 3, 1, 1, '2024-03-18', 'completed');
        INSERT INTO orders VALUES (45, 12, 10, 10, '2024-03-20', 'completed');
        INSERT INTO orders VALUES (46, 2, 7, 1, '2024-03-22', 'completed');
        INSERT INTO orders VALUES (47, 16, 3, 2, '2024-03-25', 'completed');
        INSERT INTO orders VALUES (48, 5, 14, 5, '2024-03-25', 'completed');
        INSERT INTO orders VALUES (49, 10, 12, 3, '2024-03-28', 'completed');
        INSERT INTO orders VALUES (50, 8, 4, 1, '2024-03-30', 'completed');

        -- Customers
        INSERT INTO customers VALUES (1, 'Acme Corp', 'contact@acme.com', 'New York');
        INSERT INTO customers VALUES (2, 'TechStart Inc', 'info@techstart.com', 'San Francisco');
        INSERT INTO customers VALUES (3, 'Global Trading', 'sales@globaltrading.com', 'Chicago');
        INSERT INTO customers VALUES (4, 'Local Shop', 'hello@localshop.com', 'Austin');
        INSERT INTO customers VALUES (5, 'MegaCorp', 'procurement@megacorp.com', 'New York');
        INSERT INTO customers VALUES (6, 'StartUp Labs', 'team@startuplabs.com', 'San Francisco');
        INSERT INTO customers VALUES (7, 'City Services', 'orders@cityservices.com', 'Chicago');
        INSERT INTO customers VALUES (8, 'Home Office Co', NULL, 'Austin');
        INSERT INTO customers VALUES (9, 'DataDriven LLC', 'info@datadriven.com', 'Seattle');
        INSERT INTO customers VALUES (10, 'Creative Agency', 'buy@creative.com', NULL);

        -- Customer orders
        INSERT INTO customer_orders VALUES (1, 1, 1, 2599.98, '2024-01-10');
        INSERT INTO customer_orders VALUES (2, 2, 3, 449.97, '2024-01-12');
        INSERT INTO customer_orders VALUES (3, 3, 6, 1199.98, '2024-01-15');
        INSERT INTO customer_orders VALUES (4, 5, 1, 3899.97, '2024-01-18');
        INSERT INTO customer_orders VALUES (5, 1, 7, 799.98, '2024-01-22');
        INSERT INTO customer_orders VALUES (6, 4, 2, 59.98, '2024-01-25');
        INSERT INTO customer_orders VALUES (7, 6, 13, 399.98, '2024-02-01');
        INSERT INTO customer_orders VALUES (8, 2, 5, 179.97, '2024-02-05');
        INSERT INTO customer_orders VALUES (9, 7, 9, 129.90, '2024-02-08');
        INSERT INTO customer_orders VALUES (10, 3, 4, 899.98, '2024-02-12');
        INSERT INTO customer_orders VALUES (11, 9, 12, 179.98, '2024-02-15');
        INSERT INTO customer_orders VALUES (12, 1, 3, 299.98, '2024-02-18');
        INSERT INTO customer_orders VALUES (13, 5, 6, 599.99, '2024-02-20');
        INSERT INTO customer_orders VALUES (14, 8, 8, 99.98, '2024-02-22');
        INSERT INTO customer_orders VALUES (15, 10, 11, 159.98, '2024-02-25');
        INSERT INTO customer_orders VALUES (16, 4, 14, 47.97, '2024-03-01');
        INSERT INTO customer_orders VALUES (17, 2, 1, 1299.99, '2024-03-05');
        INSERT INTO customer_orders VALUES (18, 6, 15, 74.97, '2024-03-08');
        INSERT INTO customer_orders VALUES (19, 3, 2, 89.97, '2024-03-12');
        INSERT INTO customer_orders VALUES (20, 9, 7, 399.99, '2024-03-15');
    """)
