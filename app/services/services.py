# Combined service logic for all entities in services.py
from app.db.queries import fetch_menu_items
# from app.db import dbclient


def get_menu_items():
    """
    Fetch menu items from the database for a given menu ID.
    """
    try:
        # db = next(dbclient.get_db())
        menu_items = fetch_menu_items()
        print(f"Fetched menu items: ",menu_items)
        return menu_items
    except Exception as e:
        print(f"Error fetching menu items: {e}")
        return None