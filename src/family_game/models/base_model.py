import peewee as pw

from config import settings

db = pw.SqliteDatabase(settings.database_name)


class BaseModel(pw.Model):
    class Meta:
        database = db
