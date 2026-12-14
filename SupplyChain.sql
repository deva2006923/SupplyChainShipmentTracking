
/*
PROJECT: Supply Chain Shipment Tracking and Exception Manager
DATABASE: SupplyChainDB
DBMS: Microsoft SQL Server
DIALECT: T-SQL

CONTENTS:
1. Database creation
2. Table creation and constraints
3. Sample data insertion
4. Record count verification
5. Shipment tracking view
6. Reports R1, R2 and R3
7. COMMIT and ROLLBACK demonstration
8. Table structure verification
*/

------------------------------------------------------------
-- 1. DATABASE CREATION
------------------------------------------------------------

IF DB_ID('SupplyChainDB') IS NULL
    CREATE DATABASE SupplyChainDB;
GO

USE SupplyChainDB;
GO

------------------------------------------------------------
-- 2. TABLE CREATION AND CONSTRAINTS
------------------------------------------------------------

-- 2.1 Customer

CREATE TABLE Customer (
    customer_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    address VARCHAR(250) NOT NULL
);
GO

-- 2.2 Carrier

CREATE TABLE Carrier (
    carrier_id INT IDENTITY(1,1) PRIMARY KEY,
    carrier_name VARCHAR(100) NOT NULL,
    contact_number VARCHAR(20),
    email VARCHAR(150) UNIQUE,
    fragile_certified BIT NOT NULL
        CONSTRAINT DF_Carrier_FragileCertified DEFAULT 0
);
GO

-- 2.3 Hub

CREATE TABLE Hub (
    hub_id INT IDENTITY(1,1) PRIMARY KEY,
    hub_name VARCHAR(100) NOT NULL,
    location VARCHAR(150) NOT NULL
);
GO

-- 2.4 CustomerOrder

CREATE TABLE CustomerOrder (
    order_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    weight DECIMAL(10,2) NOT NULL,
    is_fragile BIT NOT NULL DEFAULT 0,

    CONSTRAINT FK_Order_Customer
        FOREIGN KEY (customer_id)
        REFERENCES Customer(customer_id),

    CONSTRAINT CK_Order_Weight
        CHECK (weight > 0)
);
GO

-- 2.5 Shipment

CREATE TABLE Shipment (
    shipment_id INT IDENTITY(1,1) PRIMARY KEY,
    carrier_id INT NOT NULL,
    origin_hub_id INT NOT NULL,
    destination_hub_id INT NOT NULL,
    tracking_number VARCHAR(50) NOT NULL UNIQUE,
    shipment_date DATETIME2 NOT NULL,
    expected_delivery_date DATETIME2 NOT NULL,
    delivered_at DATETIME2 NULL,
    shipment_status VARCHAR(30) NOT NULL,

    CONSTRAINT FK_Shipment_Carrier
        FOREIGN KEY (carrier_id)
        REFERENCES Carrier(carrier_id),

    CONSTRAINT FK_Shipment_OriginHub
        FOREIGN KEY (origin_hub_id)
        REFERENCES Hub(hub_id),

    CONSTRAINT FK_Shipment_DestinationHub
        FOREIGN KEY (destination_hub_id)
        REFERENCES Hub(hub_id),

    CONSTRAINT CK_Shipment_Hubs
        CHECK (origin_hub_id <> destination_hub_id)
);
GO

-- 2.6 OrderShipment (Many-to-Many Junction Table)

CREATE TABLE OrderShipment (
    order_id INT NOT NULL,
    shipment_id INT NOT NULL,

    CONSTRAINT PK_OrderShipment
        PRIMARY KEY (order_id, shipment_id),

    CONSTRAINT FK_OrderShipment_Order
        FOREIGN KEY (order_id)
        REFERENCES CustomerOrder(order_id),

    CONSTRAINT FK_OrderShipment_Shipment
        FOREIGN KEY (shipment_id)
        REFERENCES Shipment(shipment_id)
);
GO

-- 2.7 ScanEvent

CREATE TABLE ScanEvent (
    scan_event_id INT IDENTITY(1,1) PRIMARY KEY,
    shipment_id INT NOT NULL,
    hub_id INT NOT NULL,
    scan_time DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    scan_status VARCHAR(50) NOT NULL,

    CONSTRAINT FK_ScanEvent_Shipment
        FOREIGN KEY (shipment_id)
        REFERENCES Shipment(shipment_id),

    CONSTRAINT FK_ScanEvent_Hub
        FOREIGN KEY (hub_id)
        REFERENCES Hub(hub_id)
);
GO

-- 2.8 ExceptionCase

CREATE TABLE ExceptionCase (
    exception_id INT IDENTITY(1,1) PRIMARY KEY,
    shipment_id INT NOT NULL,
    exception_type VARCHAR(100) NOT NULL,
    exception_description VARCHAR(500),
    opened_at DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    resolved_at DATETIME2 NULL,

    CONSTRAINT FK_Exception_Shipment
        FOREIGN KEY (shipment_id)
        REFERENCES Shipment(shipment_id)
);
GO

------------------------------------------------------------
-- 3. SAMPLE DATA INSERTION
------------------------------------------------------------

-- 3.1 Customer (5 records)

INSERT INTO Customer
(customer_name, email, phone, address)
VALUES
('Arun Kumar', 'arun@gmail.com', '9876543210', 'Chennai'),
('Priya Sharma', 'priya@gmail.com', '9876543211', 'Coimbatore'),
('Karthik Raj', 'karthik@gmail.com', '9876543212', 'Madurai'),
('Divya Kumar', 'divya@gmail.com', '9876543213', 'Trichy'),
('Rahul Kumar', 'rahul@gmail.com', '9876543214', 'Salem');
GO

-- 3.2 Carrier (5 records)

INSERT INTO Carrier
(carrier_name, contact_number, email, fragile_certified)
VALUES
('BlueDart', '9000000001', 'blue@carrier.com', 1),
('DTDC', '9000000002', 'dtdc@carrier.com', 0),
('Delhivery', '9000000003', 'delhivery@carrier.com', 0),
('Professional Couriers', '9000000004', 'pc@carrier.com', 0),
('India Post', '9000000005', 'post@carrier.com', 0);
GO

-- 3.3 Hub (5 records)

INSERT INTO Hub
(hub_name, location)
VALUES
('Chennai Hub', 'Chennai'),
('Coimbatore Hub', 'Coimbatore'),
('Madurai Hub', 'Madurai'),
('Trichy Hub', 'Trichy'),
('Salem Hub', 'Salem');
GO

-- 3.4 CustomerOrder (15 records)

INSERT INTO CustomerOrder
(customer_id, order_date, weight, is_fragile)
VALUES
(1, '2026-12-01', 2.50, 1),
(2, '2026-12-02', 5.00, 0),
(3, '2026-12-03', 3.50, 1),
(4, '2026-12-04', 8.00, 0),
(5, '2026-12-05', 1.50, 1),
(1, '2026-12-06', 4.00, 0),
(2, '2026-12-07', 6.50, 0),
(3, '2026-12-08', 2.00, 1),
(4, '2026-12-09', 9.00, 0),
(5, '2026-12-10', 3.00, 1),
(1, '2026-12-11', 7.00, 0),
(2, '2026-12-12', 2.50, 1),
(3, '2026-12-13', 5.50, 0),
(4, '2026-12-14', 4.50, 0),
(5, '2026-12-14', 6.00, 1);
GO

-- 3.5 Shipment (15 records)

INSERT INTO Shipment
(carrier_id, origin_hub_id, destination_hub_id,
 tracking_number, shipment_date,
 expected_delivery_date, delivered_at, shipment_status)
VALUES
(1, 1, 2, 'TRK1001', '2026-12-01', '2026-12-03', '2026-12-02', 'Delivered'),
(2, 2, 3, 'TRK1002', '2026-12-02', '2026-12-04', '2026-12-04', 'Delivered'),
(3, 3, 4, 'TRK1003', '2026-12-03', '2026-12-05', '2026-12-06', 'Delivered'),
(4, 4, 5, 'TRK1004', '2026-12-04', '2026-12-06', NULL, 'In Transit'),
(5, 5, 1, 'TRK1005', '2026-12-05', '2026-12-07', '2026-12-07', 'Delivered'),
(1, 1, 3, 'TRK1006', '2026-12-06', '2026-12-08', '2026-12-08', 'Delivered'),
(2, 2, 4, 'TRK1007', '2026-12-07', '2026-12-09', NULL, 'Delayed'),
(3, 3, 5, 'TRK1008', '2026-12-08', '2026-12-10', '2026-12-09', 'Delivered'),
(4, 4, 1, 'TRK1009', '2026-12-09', '2026-12-11', '2026-12-12', 'Delivered'),
(5, 5, 2, 'TRK1010', '2026-12-10', '2026-12-12', NULL, 'In Transit'),
(1, 1, 4, 'TRK1011', '2026-12-11', '2026-12-13', '2026-12-12', 'Delivered'),
(2, 2, 5, 'TRK1012', '2026-12-12', '2026-12-14', NULL, 'Delayed'),
(3, 3, 1, 'TRK1013', '2026-12-13', '2026-12-15', NULL, 'In Transit'),
(4, 4, 2, 'TRK1014', '2026-12-14', '2026-12-16', NULL, 'Created'),
(5, 5, 3, 'TRK1015', '2026-12-14', '2026-12-16', NULL, 'Created');
GO

-- 3.6 OrderShipment (15 records)

INSERT INTO OrderShipment (order_id, shipment_id)
VALUES
(1, 1), (2, 2), (3, 3), (4, 4), (5, 5),
(6, 6), (7, 7), (8, 8), (9, 9), (10, 10),
(11, 11), (12, 12), (13, 13), (14, 14),
(15, 15);
GO

-- 3.7 ScanEvent (15 records)

INSERT INTO ScanEvent
(shipment_id, hub_id, scan_time, scan_status)
VALUES
(1, 1, '2026-12-01 09:00', 'Picked Up'),
(1, 2, '2026-12-02 10:00', 'Delivered'),
(2, 2, '2026-12-02 09:00', 'Picked Up'),
(2, 3, '2026-12-04 11:00', 'Delivered'),
(3, 3, '2026-12-03 09:00', 'Picked Up'),
(3, 4, '2026-12-06 11:00', 'Delivered'),
(4, 4, '2026-12-04 10:00', 'Picked Up'),
(5, 5, '2026-12-05 10:00', 'Picked Up'),
(5, 1, '2026-12-07 12:00', 'Delivered'),
(6, 1, '2026-12-06 09:00', 'Picked Up'),
(6, 3, '2026-12-08 11:00', 'Delivered'),
(7, 2, '2026-12-07 09:00', 'Picked Up'),
(8, 3, '2026-12-08 09:00', 'Picked Up'),
(8, 5, '2026-12-09 11:00', 'Delivered'),
(9, 4, '2026-12-09 09:00', 'Picked Up');
GO

-- 3.8 ExceptionCase (5 records)

INSERT INTO ExceptionCase
(shipment_id, exception_type, exception_description,
 opened_at, resolved_at)
VALUES
(3, 'Delivery Delay', 'Shipment reached destination late',
 '2026-12-05', '2026-12-06'),
(4, 'Transit Delay', 'Shipment delayed during transit',
 '2026-12-06', NULL),
(7, 'Delivery Delay', 'Shipment delivery delayed',
 '2026-12-09', NULL),
(9, 'Delivery Delay', 'Shipment delivered after expected date',
 '2026-12-11', '2026-12-12'),
(12, 'Transit Delay', 'Shipment delayed at hub',
 '2026-12-14', NULL);
GO

------------------------------------------------------------
-- 4. RECORD COUNT VERIFICATION
------------------------------------------------------------

SELECT 'Customer' AS TableName, COUNT(*) AS TotalRecords FROM Customer
UNION ALL
SELECT 'Carrier', COUNT(*) FROM Carrier
UNION ALL
SELECT 'Hub', COUNT(*) FROM Hub
UNION ALL
SELECT 'CustomerOrder', COUNT(*) FROM CustomerOrder
UNION ALL
SELECT 'Shipment', COUNT(*) FROM Shipment
UNION ALL
SELECT 'OrderShipment', COUNT(*) FROM OrderShipment
UNION ALL
SELECT 'ScanEvent', COUNT(*) FROM ScanEvent
UNION ALL
SELECT 'ExceptionCase', COUNT(*) FROM ExceptionCase;
GO

------------------------------------------------------------
-- 5. SHIPMENT TRACKING VIEW
------------------------------------------------------------

CREATE OR ALTER VIEW vw_shipment_tracking
AS
SELECT
    s.shipment_id,
    s.tracking_number,
    c.carrier_name,
    oh.hub_name AS origin_hub,
    dh.hub_name AS destination_hub,
    s.shipment_date,
    s.expected_delivery_date,
    s.delivered_at,
    s.shipment_status
FROM Shipment s
INNER JOIN Carrier c
    ON s.carrier_id = c.carrier_id
INNER JOIN Hub oh
    ON s.origin_hub_id = oh.hub_id
INNER JOIN Hub dh
    ON s.destination_hub_id = dh.hub_id;
GO

-- View verification

SELECT * FROM vw_shipment_tracking;
GO

------------------------------------------------------------
-- 6. REPORT QUERIES
------------------------------------------------------------

-- R1: On-time delivery percentage per carrier

SELECT
    c.carrier_name,
    COUNT(*) AS total_delivered_shipments,
    SUM(
        CASE
            WHEN s.delivered_at <= s.expected_delivery_date
            THEN 1
            ELSE 0
        END
    ) AS on_time_shipments,
    CAST(
        100.0 * SUM(
            CASE
                WHEN s.delivered_at <= s.expected_delivery_date
                THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0)
        AS DECIMAL(5,2)
    ) AS on_time_delivery_percentage
FROM Shipment s
INNER JOIN Carrier c
    ON s.carrier_id = c.carrier_id
WHERE s.delivered_at IS NOT NULL
GROUP BY c.carrier_name
ORDER BY c.carrier_name;
GO

-- R2: Average transit time per route

SELECT
    oh.hub_name AS origin_hub,
    dh.hub_name AS destination_hub,
    CAST(
        AVG(
            DATEDIFF(MINUTE, s.shipment_date, s.delivered_at) / 1440.0
        )
        AS DECIMAL(10,2)
    ) AS average_transit_time_days
FROM Shipment s
INNER JOIN Hub oh
    ON s.origin_hub_id = oh.hub_id
INNER JOIN Hub dh
    ON s.destination_hub_id = dh.hub_id
WHERE s.delivered_at IS NOT NULL
GROUP BY
    oh.hub_name,
    dh.hub_name
ORDER BY
    oh.hub_name,
    dh.hub_name;
GO

-- R3: Exception cases by type

SELECT
    exception_type,
    COUNT(*) AS total_exception_cases
FROM ExceptionCase
GROUP BY exception_type
ORDER BY total_exception_cases DESC;
GO

------------------------------------------------------------
-- 7. COMMIT AND ROLLBACK DEMONSTRATION
------------------------------------------------------------

CREATE TABLE #TransactionDemo
(
    id INT PRIMARY KEY,
    description VARCHAR(100)
);

-- COMMIT demonstration

BEGIN TRANSACTION;

INSERT INTO #TransactionDemo
VALUES (1, 'COMMIT demonstration');

COMMIT TRANSACTION;

-- Verify committed record

SELECT * FROM #TransactionDemo;

-- ROLLBACK demonstration

BEGIN TRANSACTION;

INSERT INTO #TransactionDemo
VALUES (2, 'ROLLBACK demonstration');

ROLLBACK TRANSACTION;

-- Verify that only committed record remains

SELECT * FROM #TransactionDemo;

DROP TABLE #TransactionDemo;
GO

------------------------------------------------------------
-- 8. TABLE STRUCTURE VERIFICATION
------------------------------------------------------------

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME IN
(
    'Customer',
    'Carrier',
    'Hub',
    'CustomerOrder',
    'Shipment',
    'OrderShipment',
    'ScanEvent',
    'ExceptionCase'
)
ORDER BY TABLE_NAME, ORDINAL_POSITION;
GO
