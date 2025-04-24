# from dbclient import db_client
from app.db.models.models import MenuItem
from app.db.dbclient import get_db

def fetch_menu_items():
    """
    Fetch menu items from the database for a given menu ID.
    """
    try:
        db = next(get_db())
        # query = db.query(MenuItem).all()
        return db.query(MenuItem).all()
    except Exception as e:
        print(f"Error fetching menu items in query: {e}")
        return None
    

# create all queries required by the application 