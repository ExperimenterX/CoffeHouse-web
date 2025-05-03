# from dbclient import db_client
from app.db.models.models import MenuItem, Barista, Employee, Manager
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
    
def fetch_baristas():
    """
    Fetch baristas from the database.
    """
    try:
        db = next(get_db())
        # query = db.query(Barista).all()
        result = db.query(
            Employee.name,
            Employee.ssn,
            Barista.start_time,
            Barista.end_time
        ).join(Barista, Employee.ssn == Barista.ssn).all()
        return result
    except Exception as e:
        print(f"Error fetching baristas in query: {e}")
        return None    
    
def fetch_managers():
    """
    Fetch managers from the database.
    """
    try:
        db = next(get_db())
        # query = db.query(Manager).all()
        result = db.query(
            Employee.name,
            Employee.ssn,
            Manager.ownership
        ).join(Manager, Employee.ssn == Manager.ssn).all()
        return result
    except Exception as e:
        print(f"Error fetching managers in query: {e}")
        return None    

# create all queries required by the application 