-- Test data for Restaurant Management System

-- Insert additional users
INSERT INTO users (username, email, password_hash, role, first_name, last_name, phone) VALUES
('waiter2', 'waiter2@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJYz5K5K2', 'waiter', 'Alice', 'Smith', '+380501234567'),
('chef2', 'chef2@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJYz5K5K2', 'chef', 'Bob', 'Johnson', '+380501234568'),
('manager1', 'manager@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJYz5K5K2', 'manager', 'Emma', 'Williams', '+380501234569')
ON CONFLICT (username) DO NOTHING;

-- Insert customers
INSERT INTO customers (first_name, last_name, email, phone, address) VALUES
('Іван', 'Петренко', 'ivan.petrenko@email.com', '+380501111111', 'вул. Хрещатик, 1, Київ'),
('Марія', 'Коваленко', 'maria.kovalenko@email.com', '+380501111112', 'вул. Саксаганського, 10, Київ'),
('Олександр', 'Шевченко', 'oleksandr.shevchenko@email.com', '+380501111113', 'вул. Банкова, 5, Київ'),
('Олена', 'Бондаренко', 'olena.bondarenko@email.com', '+380501111114', 'вул. Лібідська, 20, Київ'),
('Дмитро', 'Мельник', 'dmytro.melnyk@email.com', '+380501111115', 'вул. Золотоворітська, 15, Київ')
ON CONFLICT (email) DO NOTHING;

-- Insert ingredients
INSERT INTO ingredients (name, unit, description) VALUES
('Помідори', 'кг', 'Свіжі помідори'),
('Моцарела', 'кг', 'Італійський сир моцарела'),
('Базилік', 'г', 'Свіжий базилік'),
('Оливкова олія', 'л', 'Оливкова олія extra virgin'),
('Телятина', 'кг', 'Свіжа телятина'),
('Картопля', 'кг', 'Молода картопля'),
('Цибуля', 'кг', 'Репчаста цибуля'),
('Морква', 'кг', 'Свіжа морква'),
('Рис', 'кг', 'Рис арборіо'),
('Креветки', 'кг', 'Великі креветки'),
('Лосось', 'кг', 'Свіжий лосось'),
('Лимон', 'шт', 'Свіжий лимон'),
('Шоколад', 'кг', 'Темний шоколад'),
('Ваніль', 'г', 'Натуральна ваніль'),
('Кава', 'кг', 'Мелена кава')
ON CONFLICT (name) DO NOTHING;

-- Insert suppliers
INSERT INTO suppliers (name, contact_person, email, phone, address) VALUES
('Fresh Market', 'Петро Іванов', 'info@freshmarket.com', '+380501234500', 'вул. Промислова, 100, Київ'),
('Seafood Co', 'Марія Сидорова', 'info@seafood.com', '+380501234501', 'вул. Морська, 50, Одеса'),
('Dairy Products Ltd', 'Олексій Коваль', 'info@dairy.com', '+380501234502', 'вул. Молочна, 25, Львів'),
('Spice World', 'Анна Петрова', 'info@spiceworld.com', '+380501234503', 'вул. Пряна, 12, Київ')
ON CONFLICT DO NOTHING;

-- Insert menu items (get category IDs first)
DO $$
DECLARE
    appetizer_id UUID;
    main_course_id UUID;
    dessert_id UUID;
    beverage_id UUID;
BEGIN
    SELECT id INTO appetizer_id FROM menu_categories WHERE name = 'Appetizers' LIMIT 1;
    SELECT id INTO main_course_id FROM menu_categories WHERE name = 'Main Courses' LIMIT 1;
    SELECT id INTO dessert_id FROM menu_categories WHERE name = 'Desserts' LIMIT 1;
    SELECT id INTO beverage_id FROM menu_categories WHERE name = 'Beverages' LIMIT 1;

    -- Appetizers
    INSERT INTO menu_items (name, description, category_id, price, cost, is_available, preparation_time) VALUES
    ('Капрезе', 'Помідори, моцарела, базилік, оливкова олія', appetizer_id, 180.00, 80.00, TRUE, 10),
    ('Брускета з томатами', 'Хліб з помідорами та базиліком', appetizer_id, 120.00, 50.00, TRUE, 8),
    ('Креветки в часнику', 'Креветки з часником та оливковою олією', appetizer_id, 250.00, 120.00, TRUE, 15)
    ON CONFLICT DO NOTHING;

    -- Main Courses
    INSERT INTO menu_items (name, description, category_id, price, cost, is_available, preparation_time) VALUES
    ('Різото з креветками', 'Рис арборіо з креветками та лимоном', main_course_id, 320.00, 150.00, TRUE, 25),
    ('Лосось з овочами', 'Лосось з картоплею та морквою', main_course_id, 380.00, 180.00, TRUE, 30),
    ('Телятина з картоплею', 'Телятина з картоплею та соусом', main_course_id, 350.00, 160.00, TRUE, 35),
    ('Паста Карбонара', 'Паста з беконом та сиром', main_course_id, 280.00, 120.00, TRUE, 20)
    ON CONFLICT DO NOTHING;

    -- Desserts
    INSERT INTO menu_items (name, description, category_id, price, cost, is_available, preparation_time) VALUES
    ('Тірамісу', 'Класичний італійський десерт', dessert_id, 150.00, 60.00, TRUE, 10),
    ('Шоколадний фондан', 'Теплий шоколадний торт', dessert_id, 140.00, 55.00, TRUE, 15),
    ('Чізкейк', 'Нью-Йоркський чізкейк', dessert_id, 130.00, 50.00, TRUE, 5)
    ON CONFLICT DO NOTHING;

    -- Beverages
    INSERT INTO menu_items (name, description, category_id, price, cost, is_available, preparation_time) VALUES
    ('Еспресо', 'Класична італійська кава', beverage_id, 50.00, 15.00, TRUE, 3),
    ('Капучіно', 'Еспресо з молоком та піною', beverage_id, 70.00, 20.00, TRUE, 5),
    ('Лате', 'Еспресо з молоком', beverage_id, 75.00, 22.00, TRUE, 5),
    ('Сік апельсиновий', 'Свіжий апельсиновий сік', beverage_id, 60.00, 25.00, TRUE, 2),
    ('Вода мінеральна', 'Мінеральна вода 0.5л', beverage_id, 40.00, 10.00, TRUE, 1)
    ON CONFLICT DO NOTHING;
END $$;

-- Insert menu item ingredients (link menu items with ingredients)
DO $$
DECLARE
    caprese_id UUID;
    bruschetta_id UUID;
    shrimp_garlic_id UUID;
    risotto_id UUID;
    salmon_id UUID;
    veal_id UUID;
    pasta_id UUID;
    tiramisu_id UUID;
    fondant_id UUID;
    cheesecake_id UUID;
    espresso_id UUID;
    
    tomato_id UUID;
    mozzarella_id UUID;
    basil_id UUID;
    oil_id UUID;
    veal_meat_id UUID;
    potato_id UUID;
    onion_id UUID;
    carrot_id UUID;
    rice_id UUID;
    shrimp_id UUID;
    salmon_fish_id UUID;
    lemon_id UUID;
    chocolate_id UUID;
    vanilla_id UUID;
    coffee_id UUID;
BEGIN
    -- Get menu item IDs
    SELECT id INTO caprese_id FROM menu_items WHERE name = 'Капрезе' LIMIT 1;
    SELECT id INTO bruschetta_id FROM menu_items WHERE name = 'Брускета з томатами' LIMIT 1;
    SELECT id INTO shrimp_garlic_id FROM menu_items WHERE name = 'Креветки в часнику' LIMIT 1;
    SELECT id INTO risotto_id FROM menu_items WHERE name = 'Різото з креветками' LIMIT 1;
    SELECT id INTO salmon_id FROM menu_items WHERE name = 'Лосось з овочами' LIMIT 1;
    SELECT id INTO veal_id FROM menu_items WHERE name = 'Телятина з картоплею' LIMIT 1;
    SELECT id INTO pasta_id FROM menu_items WHERE name = 'Паста Карбонара' LIMIT 1;
    SELECT id INTO tiramisu_id FROM menu_items WHERE name = 'Тірамісу' LIMIT 1;
    SELECT id INTO fondant_id FROM menu_items WHERE name = 'Шоколадний фондан' LIMIT 1;
    SELECT id INTO cheesecake_id FROM menu_items WHERE name = 'Чізкейк' LIMIT 1;
    SELECT id INTO espresso_id FROM menu_items WHERE name = 'Еспресо' LIMIT 1;

    -- Get ingredient IDs
    SELECT id INTO tomato_id FROM ingredients WHERE name = 'Помідори' LIMIT 1;
    SELECT id INTO mozzarella_id FROM ingredients WHERE name = 'Моцарела' LIMIT 1;
    SELECT id INTO basil_id FROM ingredients WHERE name = 'Базилік' LIMIT 1;
    SELECT id INTO oil_id FROM ingredients WHERE name = 'Оливкова олія' LIMIT 1;
    SELECT id INTO veal_meat_id FROM ingredients WHERE name = 'Телятина' LIMIT 1;
    SELECT id INTO potato_id FROM ingredients WHERE name = 'Картопля' LIMIT 1;
    SELECT id INTO onion_id FROM ingredients WHERE name = 'Цибуля' LIMIT 1;
    SELECT id INTO carrot_id FROM ingredients WHERE name = 'Морква' LIMIT 1;
    SELECT id INTO rice_id FROM ingredients WHERE name = 'Рис' LIMIT 1;
    SELECT id INTO shrimp_id FROM ingredients WHERE name = 'Креветки' LIMIT 1;
    SELECT id INTO salmon_fish_id FROM ingredients WHERE name = 'Лосось' LIMIT 1;
    SELECT id INTO lemon_id FROM ingredients WHERE name = 'Лимон' LIMIT 1;
    SELECT id INTO chocolate_id FROM ingredients WHERE name = 'Шоколад' LIMIT 1;
    SELECT id INTO vanilla_id FROM ingredients WHERE name = 'Ваніль' LIMIT 1;
    SELECT id INTO coffee_id FROM ingredients WHERE name = 'Кава' LIMIT 1;

    -- Caprese
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (caprese_id, tomato_id, 0.2),
    (caprese_id, mozzarella_id, 0.15),
    (caprese_id, basil_id, 0.01),
    (caprese_id, oil_id, 0.02)
    ON CONFLICT DO NOTHING;

    -- Bruschetta
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (bruschetta_id, tomato_id, 0.15),
    (bruschetta_id, basil_id, 0.005),
    (bruschetta_id, oil_id, 0.01)
    ON CONFLICT DO NOTHING;

    -- Shrimp garlic
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (shrimp_garlic_id, shrimp_id, 0.2),
    (shrimp_garlic_id, oil_id, 0.02)
    ON CONFLICT DO NOTHING;

    -- Risotto
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (risotto_id, rice_id, 0.15),
    (risotto_id, shrimp_id, 0.15),
    (risotto_id, lemon_id, 0.1)
    ON CONFLICT DO NOTHING;

    -- Salmon
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (salmon_id, salmon_fish_id, 0.25),
    (salmon_id, potato_id, 0.2),
    (salmon_id, carrot_id, 0.1)
    ON CONFLICT DO NOTHING;

    -- Veal
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (veal_id, veal_meat_id, 0.3),
    (veal_id, potato_id, 0.2),
    (veal_id, onion_id, 0.05)
    ON CONFLICT DO NOTHING;

    -- Tiramisu
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (tiramisu_id, coffee_id, 0.05),
    (tiramisu_id, chocolate_id, 0.05),
    (tiramisu_id, vanilla_id, 0.002)
    ON CONFLICT DO NOTHING;

    -- Fondant
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (fondant_id, chocolate_id, 0.1)
    ON CONFLICT DO NOTHING;

    -- Espresso
    INSERT INTO menu_item_ingredients (menu_item_id, ingredient_id, quantity) VALUES
    (espresso_id, coffee_id, 0.01)
    ON CONFLICT DO NOTHING;
END $$;

-- Insert inventory
DO $$
DECLARE
    tomato_id UUID;
    mozzarella_id UUID;
    basil_id UUID;
    oil_id UUID;
    veal_id UUID;
    potato_id UUID;
    onion_id UUID;
    carrot_id UUID;
    rice_id UUID;
    shrimp_id UUID;
    salmon_id UUID;
    lemon_id UUID;
    chocolate_id UUID;
    vanilla_id UUID;
    coffee_id UUID;
    
    supplier1_id UUID;
    supplier2_id UUID;
    supplier3_id UUID;
    supplier4_id UUID;
BEGIN
    -- Get ingredient IDs
    SELECT id INTO tomato_id FROM ingredients WHERE name = 'Помідори' LIMIT 1;
    SELECT id INTO mozzarella_id FROM ingredients WHERE name = 'Моцарела' LIMIT 1;
    SELECT id INTO basil_id FROM ingredients WHERE name = 'Базилік' LIMIT 1;
    SELECT id INTO oil_id FROM ingredients WHERE name = 'Оливкова олія' LIMIT 1;
    SELECT id INTO veal_id FROM ingredients WHERE name = 'Телятина' LIMIT 1;
    SELECT id INTO potato_id FROM ingredients WHERE name = 'Картопля' LIMIT 1;
    SELECT id INTO onion_id FROM ingredients WHERE name = 'Цибуля' LIMIT 1;
    SELECT id INTO carrot_id FROM ingredients WHERE name = 'Морква' LIMIT 1;
    SELECT id INTO rice_id FROM ingredients WHERE name = 'Рис' LIMIT 1;
    SELECT id INTO shrimp_id FROM ingredients WHERE name = 'Креветки' LIMIT 1;
    SELECT id INTO salmon_id FROM ingredients WHERE name = 'Лосось' LIMIT 1;
    SELECT id INTO lemon_id FROM ingredients WHERE name = 'Лимон' LIMIT 1;
    SELECT id INTO chocolate_id FROM ingredients WHERE name = 'Шоколад' LIMIT 1;
    SELECT id INTO vanilla_id FROM ingredients WHERE name = 'Ваніль' LIMIT 1;
    SELECT id INTO coffee_id FROM ingredients WHERE name = 'Кава' LIMIT 1;

    -- Get supplier IDs
    SELECT id INTO supplier1_id FROM suppliers WHERE name = 'Fresh Market' LIMIT 1;
    SELECT id INTO supplier2_id FROM suppliers WHERE name = 'Seafood Co' LIMIT 1;
    SELECT id INTO supplier3_id FROM suppliers WHERE name = 'Dairy Products Ltd' LIMIT 1;
    SELECT id INTO supplier4_id FROM suppliers WHERE name = 'Spice World' LIMIT 1;

    INSERT INTO inventory (ingredient_id, supplier_id, quantity, unit_cost, location) VALUES
    (tomato_id, supplier1_id, 50.0, 45.00, 'Холодильник 1'),
    (mozzarella_id, supplier3_id, 30.0, 120.00, 'Холодильник 2'),
    (basil_id, supplier4_id, 2.0, 150.00, 'Холодильник 1'),
    (oil_id, supplier1_id, 20.0, 80.00, 'Склад'),
    (veal_id, supplier1_id, 25.0, 200.00, 'Холодильник 2'),
    (potato_id, supplier1_id, 100.0, 25.00, 'Склад'),
    (onion_id, supplier1_id, 40.0, 20.00, 'Склад'),
    (carrot_id, supplier1_id, 35.0, 22.00, 'Склад'),
    (rice_id, supplier1_id, 50.0, 35.00, 'Склад'),
    (shrimp_id, supplier2_id, 15.0, 300.00, 'Холодильник 2'),
    (salmon_id, supplier2_id, 20.0, 400.00, 'Холодильник 2'),
    (lemon_id, supplier1_id, 50.0, 15.00, 'Холодильник 1'),
    (chocolate_id, supplier1_id, 10.0, 180.00, 'Склад'),
    (vanilla_id, supplier4_id, 0.5, 500.00, 'Склад'),
    (coffee_id, supplier1_id, 25.0, 200.00, 'Склад')
    ON CONFLICT DO NOTHING;
END $$;

-- Insert reservations
DO $$
DECLARE
    customer1_id UUID;
    customer2_id UUID;
    customer3_id UUID;
    table1_id UUID;
    table2_id UUID;
    table3_id UUID;
BEGIN
    SELECT id INTO customer1_id FROM customers WHERE email = 'ivan.petrenko@email.com' LIMIT 1;
    SELECT id INTO customer2_id FROM customers WHERE email = 'maria.kovalenko@email.com' LIMIT 1;
    SELECT id INTO customer3_id FROM customers WHERE email = 'oleksandr.shevchenko@email.com' LIMIT 1;
    
    SELECT id INTO table1_id FROM tables WHERE table_number = 'T1' LIMIT 1;
    SELECT id INTO table2_id FROM tables WHERE table_number = 'T2' LIMIT 1;
    SELECT id INTO table3_id FROM tables WHERE table_number = 'T3' LIMIT 1;

    INSERT INTO reservations (customer_id, table_id, reservation_date, reservation_time, number_of_guests, status, special_requests) VALUES
    (customer1_id, table1_id, CURRENT_DATE + INTERVAL '1 day', '19:00:00', 2, 'confirmed', 'Стіл біля вікна'),
    (customer2_id, table2_id, CURRENT_DATE + INTERVAL '2 days', '20:00:00', 4, 'confirmed', NULL),
    (customer3_id, table3_id, CURRENT_DATE + INTERVAL '3 days', '18:30:00', 3, 'confirmed', 'День народження')
    ON CONFLICT DO NOTHING;
END $$;

-- Insert orders (using stored procedure)
DO $$
DECLARE
    customer1_id UUID;
    customer2_id UUID;
    table1_id UUID;
    table2_id UUID;
    waiter1_id UUID;
    caprese_id UUID;
    risotto_id UUID;
    salmon_id UUID;
    tiramisu_id UUID;
    espresso_id UUID;
    order_id1 UUID;
    order_id2 UUID;
BEGIN
    SELECT id INTO customer1_id FROM customers WHERE email = 'ivan.petrenko@email.com' LIMIT 1;
    SELECT id INTO customer2_id FROM customers WHERE email = 'maria.kovalenko@email.com' LIMIT 1;
    SELECT id INTO table1_id FROM tables WHERE table_number = 'T1' LIMIT 1;
    SELECT id INTO table2_id FROM tables WHERE table_number = 'T2' LIMIT 1;
    SELECT id INTO waiter1_id FROM users WHERE username = 'waiter1' LIMIT 1;
    
    SELECT id INTO caprese_id FROM menu_items WHERE name = 'Капрезе' LIMIT 1;
    SELECT id INTO risotto_id FROM menu_items WHERE name = 'Різото з креветками' LIMIT 1;
    SELECT id INTO salmon_id FROM menu_items WHERE name = 'Лосось з овочами' LIMIT 1;
    SELECT id INTO tiramisu_id FROM menu_items WHERE name = 'Тірамісу' LIMIT 1;
    SELECT id INTO espresso_id FROM menu_items WHERE name = 'Еспресо' LIMIT 1;

    -- Order 1
    SELECT sp_create_order(
        customer1_id,
        table1_id,
        waiter1_id,
        jsonb_build_array(
            jsonb_build_object('menu_item_id', caprese_id, 'quantity', 1, 'special_instructions', NULL),
            jsonb_build_object('menu_item_id', risotto_id, 'quantity', 2, 'special_instructions', 'Без лимону'),
            jsonb_build_object('menu_item_id', tiramisu_id, 'quantity', 1, 'special_instructions', NULL),
            jsonb_build_object('menu_item_id', espresso_id, 'quantity', 2, 'special_instructions', NULL)
        ),
        'Перше замовлення'
    ) INTO order_id1;

    -- Order 2
    SELECT sp_create_order(
        customer2_id,
        table2_id,
        waiter1_id,
        jsonb_build_array(
            jsonb_build_object('menu_item_id', salmon_id, 'quantity', 1, 'special_instructions', 'Добре прожарений'),
            jsonb_build_object('menu_item_id', espresso_id, 'quantity', 1, 'special_instructions', NULL)
        ),
        NULL
    ) INTO order_id2;

    -- Update order statuses
    UPDATE orders SET status = 'served' WHERE id = order_id1;
    UPDATE orders SET status = 'preparing' WHERE id = order_id2;
END $$;

-- Insert payments
DO $$
DECLARE
    order1_id UUID;
    order2_id UUID;
    waiter1_id UUID;
BEGIN
    SELECT id INTO order1_id FROM orders ORDER BY created_at DESC LIMIT 1 OFFSET 1;
    SELECT id INTO order2_id FROM orders ORDER BY created_at DESC LIMIT 1;
    SELECT id INTO waiter1_id FROM users WHERE username = 'waiter1' LIMIT 1;

    INSERT INTO payments (order_id, amount, payment_method, payment_status, processed_by) VALUES
    (order1_id, (SELECT total_amount FROM orders WHERE id = order1_id), 'card', 'completed', waiter1_id),
    (order2_id, (SELECT total_amount FROM orders WHERE id = order2_id), 'cash', 'pending', waiter1_id)
    ON CONFLICT DO NOTHING;
END $$;

-- Insert reviews
DO $$
DECLARE
    customer1_id UUID;
    customer2_id UUID;
    order1_id UUID;
    order2_id UUID;
BEGIN
    SELECT id INTO customer1_id FROM customers WHERE email = 'ivan.petrenko@email.com' LIMIT 1;
    SELECT id INTO customer2_id FROM customers WHERE email = 'maria.kovalenko@email.com' LIMIT 1;
    SELECT id INTO order1_id FROM orders ORDER BY created_at DESC LIMIT 1 OFFSET 1;
    SELECT id INTO order2_id FROM orders ORDER BY created_at DESC LIMIT 1;

    INSERT INTO reviews (customer_id, order_id, rating, comment) VALUES
    (customer1_id, order1_id, 5, 'Чудова їжа та обслуговування!'),
    (customer2_id, order2_id, 4, 'Добре, але можна краще')
    ON CONFLICT DO NOTHING;
END $$;

-- Insert staff schedules
DO $$
DECLARE
    waiter1_id UUID;
    waiter2_id UUID;
    chef1_id UUID;
BEGIN
    SELECT id INTO waiter1_id FROM users WHERE username = 'waiter1' LIMIT 1;
    SELECT id INTO waiter2_id FROM users WHERE username = 'waiter2' LIMIT 1;
    SELECT id INTO chef1_id FROM users WHERE username = 'chef1' LIMIT 1;

    INSERT INTO staff_schedules (user_id, work_date, start_time, end_time, role) VALUES
    (waiter1_id, CURRENT_DATE, '10:00:00', '18:00:00', 'waiter'),
    (waiter2_id, CURRENT_DATE, '18:00:00', '02:00:00', 'waiter'),
    (chef1_id, CURRENT_DATE, '09:00:00', '17:00:00', 'chef'),
    (waiter1_id, CURRENT_DATE + INTERVAL '1 day', '10:00:00', '18:00:00', 'waiter'),
    (chef1_id, CURRENT_DATE + INTERVAL '1 day', '09:00:00', '17:00:00', 'chef')
    ON CONFLICT DO NOTHING;
END $$;

