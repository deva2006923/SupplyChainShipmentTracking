
import unittest

from util.DBConnUtil import DBConnUtil


class TestDatabaseConnections(unittest.TestCase):

    def test_sql_server_connection(self):
        database_name = DBConnUtil.test_sql_connection()

        self.assertEqual(database_name, "SupplyChainDB")

        print(
            "\nSQL Server connected successfully!"
        )
        print("Database:", database_name)

    def test_mongodb_connection(self):
        collection_name = DBConnUtil.test_mongo_connection()

        self.assertEqual(collection_name, "activity_log")

        print(
            "\nMongoDB connected successfully!"
        )
        print("Collection:", collection_name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
