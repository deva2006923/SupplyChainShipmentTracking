from datetime import datetime, timezone

from util.DBConnUtil import DBConnUtil


class MongoLogDAO:

    @staticmethod
    def log_activity(action, details):
        client = None

        try:
            client = DBConnUtil.get_mongo_client()

            collection = DBConnUtil.get_mongo_collection(client)

            document = {
                "action": action,
                "details": details,
                "created_at": datetime.now(timezone.utc)
            }

            collection.insert_one(document)

        finally:
            if client:
                client.close()