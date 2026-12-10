from bson import ObjectId

class Service:
    def serialize(self, document):
        """Converts a MongoDB document into a serializable dictionary."""
        for key, value in document.items():
            if isinstance(value, ObjectId):
                document[key] = str(value)  # Convert ObjectId to string
        return document
