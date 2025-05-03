# Combined service logic for all entities in services.py
from app.db.queries import fetch_menu_items, fetch_baristas, fetch_managers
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
    
def get_baristas():
    """
    Fetch baristas from the database.
    """
    try:
        baristas = fetch_baristas()
        print(f"Fetched baristas: ",baristas)
        return baristas
    except Exception as e:
        print(f"Error fetching baristas: {e}")
        return None

def get_managers():
    """
    Fetch managers from the database.
    """
    try:
        managers = fetch_managers()
        print(f"Fetched managers: ",managers)
        return managers
    except Exception as e:
        print(f"Error fetching managers: {e}")
        return None    
# def delete_barista_by_id(barista_id):
#     """
#     Delete a barista by ID.
#     """
#     try:
#         result = delete_barista(barista_id)
#         print(f"Deleted barista with ID {barista_id}: ",result)
#         return result
#     except Exception as e:
#         print(f"Error deleting barista with ID {barista_id}: {e}")
#         return None