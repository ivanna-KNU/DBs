-- Restaurant Management Database System
-- Initialization script with 15+ tables, stored procedures, functions, triggers, views, and indexes

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- TABLES
-- ============================================

-- 1. Users table (system users: admins, waiters, chefs)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'waiter', 'chef', 'manager')),
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by_user_id UUID REFERENCES users(id),
    deleted_at TIMESTAMP NULL
);

-- 2. Customers table
CREATE TABLE customers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by_user_id UUID REFERENCES users(id)
);

-- 3. Tables table
CREATE TABLE tables (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    table_number VARCHAR(10) UNIQUE NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    location VARCHAR(50), -- e.g., 'indoor', 'outdoor', 'vip'
    status VARCHAR(20) DEFAULT 'available' CHECK (status IN ('available', 'occupied', 'reserved', 'maintenance')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Menu Categories table
CREATE TABLE menu_categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Menu Items table (with soft delete and audit)
CREATE TABLE menu_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    category_id UUID NOT NULL REFERENCES menu_categories(id),
    price DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
    cost DECIMAL(10, 2) CHECK (cost >= 0),
    is_available BOOLEAN DEFAULT TRUE,
    preparation_time INTEGER, -- in minutes
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by_user_id UUID REFERENCES users(id),
    deleted_at TIMESTAMP NULL
);

-- 6. Ingredients table
CREATE TABLE ingredients (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    unit VARCHAR(20) NOT NULL, -- e.g., 'kg', 'liter', 'piece'
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Menu Item Ingredients (many-to-many)
CREATE TABLE menu_item_ingredients (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    menu_item_id UUID NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    ingredient_id UUID NOT NULL REFERENCES ingredients(id) ON DELETE CASCADE,
    quantity DECIMAL(10, 3) NOT NULL CHECK (quantity > 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(menu_item_id, ingredient_id)
);

-- 8. Suppliers table
CREATE TABLE suppliers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. Inventory table (with audit)
CREATE TABLE inventory (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ingredient_id UUID NOT NULL REFERENCES ingredients(id),
    supplier_id UUID REFERENCES suppliers(id),
    quantity DECIMAL(10, 3) NOT NULL CHECK (quantity >= 0),
    unit_cost DECIMAL(10, 2) CHECK (unit_cost >= 0),
    expiry_date DATE,
    location VARCHAR(50), -- storage location
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by_user_id UUID REFERENCES users(id)
);

-- 10. Orders table (with soft delete and audit)
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_number VARCHAR(20) UNIQUE NOT NULL,
    customer_id UUID REFERENCES customers(id),
    table_id UUID NOT NULL REFERENCES tables(id),
    waiter_id UUID REFERENCES users(id),
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'preparing', 'ready', 'served', 'cancelled', 'paid')),
    total_amount DECIMAL(10, 2) DEFAULT 0 CHECK (total_amount >= 0),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by_user_id UUID REFERENCES users(id),
    deleted_at TIMESTAMP NULL
);

-- 11. Order Items table
CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id UUID NOT NULL REFERENCES menu_items(id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price >= 0),
    subtotal DECIMAL(10, 2) NOT NULL CHECK (subtotal >= 0),
    special_instructions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 12. Reservations table (with soft delete)
CREATE TABLE reservations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id UUID NOT NULL REFERENCES customers(id),
    table_id UUID NOT NULL REFERENCES tables(id),
    reservation_date DATE NOT NULL,
    reservation_time TIME NOT NULL,
    number_of_guests INTEGER NOT NULL CHECK (number_of_guests > 0),
    status VARCHAR(20) DEFAULT 'confirmed' CHECK (status IN ('confirmed', 'cancelled', 'completed', 'no_show')),
    special_requests TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);

-- 13. Payments table
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID NOT NULL REFERENCES orders(id),
    amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
    payment_method VARCHAR(20) NOT NULL CHECK (payment_method IN ('cash', 'card', 'online', 'split')),
    payment_status VARCHAR(20) DEFAULT 'pending' CHECK (payment_status IN ('pending', 'completed', 'failed', 'refunded')),
    transaction_id VARCHAR(100),
    processed_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 14. Reviews table (with soft delete)
CREATE TABLE reviews (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id UUID NOT NULL REFERENCES customers(id),
    order_id UUID REFERENCES orders(id),
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);

-- 15. Staff Schedules table
CREATE TABLE staff_schedules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id),
    work_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    role VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, work_date, start_time)
);

-- ============================================
-- INDEXES
-- ============================================

-- B-tree indexes
CREATE INDEX idx_orders_created_at ON orders(created_at);
CREATE INDEX idx_menu_items_category_id ON menu_items(category_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_inventory_ingredient_id ON inventory(ingredient_id);

-- Partial index (for pending orders)
CREATE INDEX idx_orders_pending ON orders(status) WHERE status = 'pending';

-- Composite index
CREATE INDEX idx_order_items_composite ON order_items(order_id, menu_item_id);
CREATE INDEX idx_menu_item_ingredients_composite ON menu_item_ingredients(menu_item_id, ingredient_id);

-- Indexes for soft delete queries
CREATE INDEX idx_orders_deleted_at ON orders(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_menu_items_deleted_at ON menu_items(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_reservations_deleted_at ON reservations(deleted_at) WHERE deleted_at IS NULL;

-- ============================================
-- VIEWS
-- ============================================

-- View: Active menu items (excluding soft-deleted)
CREATE VIEW v_active_menu_items AS
SELECT 
    mi.id,
    mi.name,
    mi.description,
    mi.price,
    mi.cost,
    mi.is_available,
    mi.preparation_time,
    mc.name AS category_name,
    mc.display_order
FROM menu_items mi
INNER JOIN menu_categories mc ON mi.category_id = mc.id
WHERE mi.deleted_at IS NULL
ORDER BY mc.display_order, mi.name;

-- View: Order summary with customer and table info
CREATE VIEW v_order_summary AS
SELECT 
    o.id,
    o.order_number,
    o.status,
    o.total_amount,
    o.created_at,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.email AS customer_email,
    t.table_number,
    u.first_name || ' ' || u.last_name AS waiter_name,
    COUNT(oi.id) AS items_count
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.id
INNER JOIN tables t ON o.table_id = t.id
LEFT JOIN users u ON o.waiter_id = u.id
LEFT JOIN order_items oi ON o.id = oi.order_id
WHERE o.deleted_at IS NULL
GROUP BY o.id, o.order_number, o.status, o.total_amount, o.created_at, 
         c.first_name, c.last_name, c.email, t.table_number, u.first_name, u.last_name;

-- View: Low stock inventory
CREATE VIEW v_inventory_low_stock AS
SELECT 
    i.id,
    ing.name AS ingredient_name,
    ing.unit,
    SUM(i.quantity) AS total_quantity,
    MIN(i.expiry_date) AS earliest_expiry,
    s.name AS supplier_name
FROM inventory i
INNER JOIN ingredients ing ON i.ingredient_id = ing.id
LEFT JOIN suppliers s ON i.supplier_id = s.id
GROUP BY i.id, ing.name, ing.unit, s.name
HAVING SUM(i.quantity) < 10 -- threshold for low stock
ORDER BY total_quantity ASC;

-- ============================================
-- FUNCTIONS
-- ============================================

-- Function: Get available tables for a date/time
CREATE OR REPLACE FUNCTION fn_get_available_tables(
    p_reservation_date DATE,
    p_reservation_time TIME
)
RETURNS TABLE (
    table_id UUID,
    table_number VARCHAR,
    capacity INTEGER,
    location VARCHAR
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        t.id,
        t.table_number,
        t.capacity,
        t.location
    FROM tables t
    WHERE t.status = 'available'
        AND t.id NOT IN (
            SELECT r.table_id
            FROM reservations r
            WHERE r.reservation_date = p_reservation_date
                AND r.reservation_time = p_reservation_time
                AND r.status = 'confirmed'
                AND r.deleted_at IS NULL
        )
        AND t.id NOT IN (
            SELECT o.table_id
            FROM orders o
            WHERE DATE(o.created_at) = p_reservation_date
                AND o.status NOT IN ('cancelled', 'paid')
                AND o.deleted_at IS NULL
        )
    ORDER BY t.capacity, t.table_number;
END;
$$ LANGUAGE plpgsql;

-- Function: Get menu item price (with potential discount logic)
CREATE OR REPLACE FUNCTION fn_get_menu_item_price(
    p_menu_item_id UUID,
    p_quantity INTEGER DEFAULT 1
)
RETURNS DECIMAL(10, 2) AS $$
DECLARE
    v_base_price DECIMAL(10, 2);
    v_discount DECIMAL(10, 2) := 0;
BEGIN
    SELECT price INTO v_base_price
    FROM menu_items
    WHERE id = p_menu_item_id AND deleted_at IS NULL;
    
    IF v_base_price IS NULL THEN
        RETURN 0;
    END IF;
    
    -- Example discount logic: 10% off for orders of 5 or more
    IF p_quantity >= 5 THEN
        v_discount := v_base_price * 0.10;
    END IF;
    
    RETURN (v_base_price - v_discount) * p_quantity;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- STORED PROCEDURES
-- ============================================

-- Stored Procedure: Create order with validation
CREATE OR REPLACE FUNCTION sp_create_order(
    p_customer_id UUID,
    p_table_id UUID,
    p_waiter_id UUID,
    p_order_items JSONB,
    p_notes TEXT DEFAULT NULL
)
RETURNS UUID AS $$
DECLARE
    v_order_id UUID;
    v_order_number VARCHAR(20);
    v_item JSONB;
    v_menu_item_id UUID;
    v_quantity INTEGER;
    v_unit_price DECIMAL(10, 2);
    v_subtotal DECIMAL(10, 2);
    v_total DECIMAL(10, 2) := 0;
BEGIN
    -- Generate order number
    v_order_number := 'ORD-' || TO_CHAR(CURRENT_TIMESTAMP, 'YYYYMMDD') || '-' || 
                      LPAD(NEXTVAL('order_sequence')::TEXT, 4, '0');
    
    -- Check if table is available
    IF NOT EXISTS (
        SELECT 1 FROM tables WHERE id = p_table_id AND status = 'available'
    ) THEN
        RAISE EXCEPTION 'Table is not available';
    END IF;
    
    -- Create order
    INSERT INTO orders (order_number, customer_id, table_id, waiter_id, notes, status)
    VALUES (v_order_number, p_customer_id, p_table_id, p_waiter_id, p_notes, 'pending')
    RETURNING id INTO v_order_id;
    
    -- Process order items
    FOR v_item IN SELECT * FROM jsonb_array_elements(p_order_items)
    LOOP
        v_menu_item_id := (v_item->>'menu_item_id')::UUID;
        v_quantity := (v_item->>'quantity')::INTEGER;
        
        -- Get price using function
        v_unit_price := fn_get_menu_item_price(v_menu_item_id, v_quantity) / v_quantity;
        v_subtotal := v_unit_price * v_quantity;
        v_total := v_total + v_subtotal;
        
        -- Insert order item
        INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, subtotal, special_instructions)
        VALUES (v_order_id, v_menu_item_id, v_quantity, v_unit_price, v_subtotal, v_item->>'special_instructions');
    END LOOP;
    
    -- Update order total
    UPDATE orders SET total_amount = v_total WHERE id = v_order_id;
    
    -- Update table status
    UPDATE tables SET status = 'occupied' WHERE id = p_table_id;
    
    RETURN v_order_id;
END;
$$ LANGUAGE plpgsql;

-- Create sequence for order numbers
CREATE SEQUENCE IF NOT EXISTS order_sequence START 1;

-- Stored Procedure: Update inventory
CREATE OR REPLACE FUNCTION sp_update_inventory(
    p_ingredient_id UUID,
    p_quantity_change DECIMAL(10, 3),
    p_unit_cost DECIMAL(10, 2) DEFAULT NULL,
    p_supplier_id UUID DEFAULT NULL,
    p_updated_by_user_id UUID DEFAULT NULL
)
RETURNS UUID AS $$
DECLARE
    v_inventory_id UUID;
    v_current_quantity DECIMAL(10, 3);
BEGIN
    -- Check if inventory record exists
    SELECT id, quantity INTO v_inventory_id, v_current_quantity
    FROM inventory
    WHERE ingredient_id = p_ingredient_id
    ORDER BY created_at DESC
    LIMIT 1;
    
    IF v_inventory_id IS NULL THEN
        -- Create new inventory record
        INSERT INTO inventory (ingredient_id, supplier_id, quantity, unit_cost, updated_by_user_id)
        VALUES (p_ingredient_id, p_supplier_id, p_quantity_change, p_unit_cost, p_updated_by_user_id)
        RETURNING id INTO v_inventory_id;
    ELSE
        -- Update existing inventory
        UPDATE inventory
        SET quantity = quantity + p_quantity_change,
            unit_cost = COALESCE(p_unit_cost, unit_cost),
            supplier_id = COALESCE(p_supplier_id, supplier_id),
            updated_by_user_id = COALESCE(p_updated_by_user_id, updated_by_user_id),
            updated_at = CURRENT_TIMESTAMP
        WHERE id = v_inventory_id;
        
        -- Check for negative quantity
        IF (SELECT quantity FROM inventory WHERE id = v_inventory_id) < 0 THEN
            RAISE EXCEPTION 'Insufficient inventory quantity';
        END IF;
    END IF;
    
    RETURN v_inventory_id;
END;
$$ LANGUAGE plpgsql;

-- Stored Procedure: Calculate order total
CREATE OR REPLACE FUNCTION sp_calculate_order_total(p_order_id UUID)
RETURNS DECIMAL(10, 2) AS $$
DECLARE
    v_total DECIMAL(10, 2);
BEGIN
    SELECT COALESCE(SUM(subtotal), 0) INTO v_total
    FROM order_items
    WHERE order_id = p_order_id;
    
    UPDATE orders
    SET total_amount = v_total,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = p_order_id;
    
    RETURN v_total;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- TRIGGERS
-- ============================================

-- Trigger function: Update timestamp
CREATE OR REPLACE FUNCTION trg_update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to tables with updated_at
CREATE TRIGGER trg_users_update_timestamp
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_customers_update_timestamp
    BEFORE UPDATE ON customers
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_tables_update_timestamp
    BEFORE UPDATE ON tables
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_menu_categories_update_timestamp
    BEFORE UPDATE ON menu_categories
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_menu_items_update_timestamp
    BEFORE UPDATE ON menu_items
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_ingredients_update_timestamp
    BEFORE UPDATE ON ingredients
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_suppliers_update_timestamp
    BEFORE UPDATE ON suppliers
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_inventory_update_timestamp
    BEFORE UPDATE ON inventory
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_orders_update_timestamp
    BEFORE UPDATE ON orders
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_reservations_update_timestamp
    BEFORE UPDATE ON reservations
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_payments_update_timestamp
    BEFORE UPDATE ON payments
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_reviews_update_timestamp
    BEFORE UPDATE ON reviews
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

CREATE TRIGGER trg_staff_schedules_update_timestamp
    BEFORE UPDATE ON staff_schedules
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

-- Trigger function: Audit order changes
CREATE OR REPLACE FUNCTION trg_audit_order_changes()
RETURNS TRIGGER AS $$
BEGIN
    -- Log significant changes (status changes, total amount changes)
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        -- Could insert into audit_log table if needed
        RAISE NOTICE 'Order % status changed from % to %', NEW.id, OLD.status, NEW.status;
    END IF;
    
    IF OLD.total_amount IS DISTINCT FROM NEW.total_amount THEN
        RAISE NOTICE 'Order % total amount changed from % to %', NEW.id, OLD.total_amount, NEW.total_amount;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_order_changes
    AFTER UPDATE ON orders
    FOR EACH ROW
    EXECUTE FUNCTION trg_audit_order_changes();

-- ============================================
-- SAMPLE DATA (optional, for testing)
-- ============================================

-- Insert sample menu categories
INSERT INTO menu_categories (name, description, display_order) VALUES
('Appetizers', 'Start your meal with our delicious appetizers', 1),
('Main Courses', 'Hearty main dishes', 2),
('Desserts', 'Sweet endings to your meal', 3),
('Beverages', 'Drinks and refreshments', 4);

-- Insert sample users
INSERT INTO users (username, email, password_hash, role, first_name, last_name) VALUES
('admin', 'admin@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJYz5K5K2', 'admin', 'Admin', 'User'),
('waiter1', 'waiter1@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJYz5K5K2', 'waiter', 'John', 'Waiter'),
('chef1', 'chef1@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJYz5K5K2', 'chef', 'Jane', 'Chef');

-- Insert sample tables
INSERT INTO tables (table_number, capacity, location, status) VALUES
('T1', 2, 'indoor', 'available'),
('T2', 4, 'indoor', 'available'),
('T3', 4, 'indoor', 'available'),
('T4', 6, 'outdoor', 'available'),
('T5', 8, 'vip', 'available');

