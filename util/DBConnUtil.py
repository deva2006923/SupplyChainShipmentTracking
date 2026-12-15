
import pyodbc
from pymongo import MongoClient

from util.DBPropertyUtil import DBPropertyUtil


class DBConnUtil:

    @staticmethod
    def get_sql_connection():
        server = DBPropertyUtil.get_property(
            "SQL_SERVER", "server"
        )
        database = DBPropertyUtil.get_property(
            "SQL_SERVER", "database"
        )
        driver = DBPropertyUtil.get_property(
            "SQL_SERVER", "driver"
        )
        encrypt = DBPropertyUtil.get_property(
            "SQL_SERVER", "encrypt"
        )
        trust_certificate = DBPropertyUtil.get_property(
            "SQL_SERVER", "trust_server_certificate"
        )

        available_drivers = pyodbc.drivers()

        if driver not in available_drivers:
            raise RuntimeError(
                f"{driver} is not installed. "
                f"Available ODBC drivers: {available_drivers}"
            )

        connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            "Trusted_Connection=yes;"
            f"Encrypt={encrypt};"
            f"TrustServerCertificate={trust_certificate};"
        )

        return pyodbc.connect(
            connection_string,
            timeout=10
        )

    @staticmethod
    def get_mongo_client():
        connection_string = DBPropertyUtil.get_property(
            "MONGODB", "connection_string"
        )

        client = MongoClient(
            connection_string,
            serverSelectionTimeoutMS=5000
        )

        try:
            client.admin.command("ping")
            return client
        except Exception:
            client.close()
            raise

    @staticmethod
    def get_mongo_collection(client):
        database_name = DBPropertyUtil.get_property(
            "MONGODB", "database"
        )

        collection_name = DBPropertyUtil.get_property(
            "MONGODB", "collection"
        )

        database = client[database_name]

        return database[collection_name]

    @staticmethod
    def test_sql_connection():
        connection = None
        cursor = None

        try:
            connection = DBConnUtil.get_sql_connection()
            cursor = connection.cursor()

            cursor.execute("SELECT DB_NAME()")
            result = cursor.fetchone()

            return result[0]

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    @staticmethod
    def test_mongo_connection():
        client = None

        try:
            client = DBConnUtil.get_mongo_client()

            collection = DBConnUtil.get_mongo_collection(
                client
            )

            return collection.name

        finally:
            if client:
                client.close()


if __name__ == "__main__":
    print("SQL Database:", DBConnUtil.test_sql_connection())
    print("MongoDB Collection:", DBConnUtil.test_mongo_connection())
