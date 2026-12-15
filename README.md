# Supply Chain Shipment Tracking and Exception Manager

A Python console application for managing customers, customer orders, carriers, shipments, shipment scans, freight charges and shipment exception cases. The application uses Microsoft SQL Server for relational data and MongoDB for activity logs.

## Features

- Create customers and customer orders.
- Register carriers and record fragile-goods certification.
- Create shipments and associate one or more customer orders with a shipment.
- Enforce fragile-carrier certification when a shipment contains fragile orders.
- Record shipment scans using the valid status sequence: `Created → InTransit → OutForDelivery → Delivered`.
- Prevent delivered shipments from being modified or receiving new scan events.
- Calculate freight charges using configurable weight slabs.
- Open and resolve shipment exception cases.
- Create delivery-delay exception cases for shipments more than 24 hours past the expected delivery time when shipment scans are processed.
- Store application activity logs in MongoDB.
- Run SQL reports for carrier on-time delivery, average route transit time and exception counts.

## Technology Stack

- Python
- Microsoft SQL Server Express
- T-SQL
- MongoDB
- `pyodbc`
- `pymongo`
- ODBC Driver 17 for SQL Server

## Project Structure

```text
SupplyChainShipmentTracking/
├── dao/                 # SQL Server data access and MongoDB activity logging
├── entity/              # Application entity classes
├── exception/           # Custom application exceptions
├── main/                # Main package directory
├── service/             # Business logic and service implementations
├── sql/                 # SQL scripts directory, if used in the local workspace
├── tests/               # Unit and integration tests
├── util/                # Configuration loading and database connections
├── config.ini           # SQL Server, MongoDB and freight configuration
├── MainModule.py        # Console application entry point
├── SchedulerModule.py   # Scheduler module
├── SupplyChain.sql      # Database creation, schema, sample data, view and reports
├── requirements.txt     # Python dependencies
└── README.md
```

## Prerequisites

Install and configure the following before running the application:

1. Python 3.
2. Microsoft SQL Server Express.
3. SQL Server Management Studio (SSMS), to execute the database script.
4. ODBC Driver 17 for SQL Server.
5. MongoDB Community Server running locally.

The current configuration uses SQL Server instance `localhost\\SQLEXPRESS` and local MongoDB at `mongodb://localhost:27017/`.

## Setup

### 1. Clone the repository

```powershell
git clone https://github.com/deva2006923/SupplyChainShipmentTracking.git
cd SupplyChainShipmentTracking
```

### 2. Create and activate a Python virtual environment (recommended)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The requirements file contains:

- `pyodbc`
- `pymongo`

### 4. Configure the databases

Edit `config.ini` if your local database or server settings differ.

Current configuration:

| Setting | Value |
|---|---|
| SQL Server instance | `localhost\SQLEXPRESS` |
| SQL Server database | `SupplyChainDB` |
| SQL Server authentication | Windows trusted connection |
| SQL Server driver | ODBC Driver 17 for SQL Server |
| MongoDB connection | `mongodb://localhost:27017/` |
| MongoDB database | `SupplyChainLogs` |
| MongoDB collection | `activity_log` |

Make sure the configured SQL Server instance and MongoDB service are running before starting the application.

### 5. Create and populate the SQL Server database

1. Open SQL Server Management Studio.
2. Connect to the SQL Server instance configured in `config.ini`.
3. Open `SupplyChain.sql`.
4. Execute the complete script.

The script creates `SupplyChainDB`, creates the relational tables and constraints, inserts sample records, creates the `vw_shipment_tracking` view, and runs the included report and verification queries.

The script includes database creation and table creation statements. Run it against a clean project database; do not rerun it against an existing database containing the same tables unless you have reset that database first.

### 6. Configure MongoDB

Start the MongoDB service locally. The application connects to the configured MongoDB database and collection and writes activity documents to `SupplyChainLogs.activity_log`.

## Run the Application

From the project root directory, run:

```powershell
python MainModule.py
```

The console menu provides these operations:

1. Create Customer
2. Create Customer Order
3. Register Carrier
4. Create Shipment
5. Record Shipment Scan
6. Update Shipment Status
7. Calculate Freight Charge
8. Open Shipment Exception
9. Resolve Shipment Exception
0. Exit

For date and time inputs, use this format:

```text
YYYY-MM-DD HH:MM:SS
```

## Freight Configuration

Freight slabs are read from the `[FREIGHT]` section in `config.ini`.

Current configured example:

```ini
[FREIGHT]
slabs = 5:100,10:180,20:300
```

The values above are configurable project example values; they are not stated as official carrier rates. Each entry represents `maximum_weight:charge`. The application selects the first configured slab whose maximum weight covers the entered weight. A weight above all configured limits is rejected.

## Run the Tests

From the project root directory, run:

```powershell
python -m unittest discover -v
```

Latest recorded local test run:

```text
Ran 35 tests
OK
```

The test suite covers freight configuration and validation, custom exceptions, database connectivity, DAO integration, service operations, shipment status transitions, fragile-carrier rules, delivered-shipment protection and exception handling.

The database connectivity and integration tests require the configured SQL Server and MongoDB services to be available.

## Database Tables

The SQL script defines the following tables:

- `Customer`
- `Carrier`
- `Hub`
- `CustomerOrder`
- `Shipment`
- `OrderShipment`
- `ScanEvent`
- `ExceptionCase`

`OrderShipment` is the junction table linking customer orders and shipments.

## Screenshots

The following screenshots show the application menu, key operations and test execution.

### Main Menu
![Main application menu](Screenshots/main%20menu.png)

### Customer Creation
![Customer creation](Screenshots/customer%20creation.png)

### Shipment Tracking
![Shipment tracking](Screenshots/shipment%20tracking.png)

### Freight Calculation
![Freight calculation](Screenshots/freight%20calculation.png)

### Exception Management
![Exception management](Screenshots/exception%20management.png)

### Test Results
![Unit test results](Screenshots/test%20result.png)

## Business Rules

- Shipment scans must follow the defined status sequence.
- A shipment more than 24 hours past its expected delivery time is eligible for a delivery-delay exception when scan processing triggers the overdue-exception check.
- Fragile orders must be assigned to a carrier certified for fragile goods.
- A delivered shipment cannot be modified or receive additional scan events.
- Freight charges are calculated using the configured weight slabs.

## Repository

https://github.com/deva2006923/SupplyChainShipmentTracking
