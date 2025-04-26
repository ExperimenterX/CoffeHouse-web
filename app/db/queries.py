# from dbclient import db_client
import re
from app.db.models.models import MenuItem, Employee, Barista, Manager, CustomerOrder, InventoryItem, Promotion, PromoWindow, PromotedMenuItems, Recipe, RecipeSteps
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

def add_employee(employee_data):
    """
    Add a new employee to the database.
    """
    # employee_data should be a dictionary containing employee details
    # e.g., {ssn, name, email, salary}
    required_fields = ['ssn', 'name', 'email', 'salary']

    # check if all required fields are present
    for field in required_fields:
        if field not in employee_data:
            raise ValueError(f"Missing required field: {field}")
    
    # validate ssn format
    if not isinstance(employee_data['ssn'], str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', employee_data['ssn']):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    # validate email format
    if not isinstance(employee_data['email'], str) or not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', employee_data['email']):
        raise ValueError("Invalid email format")

    #validate salary format
    if not isinstance(employee_data['salary'], (int, float)) or employee_data['salary'] < 0:
        raise ValueError("Invalid salary format. Salary must be a positive number")

    try:
        db = next(get_db())

        # Add the employee to the employee table
        new_employee = Employee(**employee_data)
        db.add(new_employee)

        # Add employee to the barista table
        new_barista = Barista(ssn=employee_data['ssn'])
        db.add(new_barista)

        db.commit()
        return new_employee
    except Exception as e:
        print(f"Error adding employee in query: {e}")
        return None

def add_manager(ssn, ownership):
    """
    Add a new manager to the database.
    """
    # validate ssn format
    if not isinstance('ssn', str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', 'ssn'):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    # ownership should be a float between 0 and 100
    if not isinstance(ownership, (int, float)) or not (0 <= ownership <= 100):
        raise ValueError("Invalid ownership percentage. Must be between 0 and 100")

    try:
        db = next(get_db())

        # get existing managers
        existing_manager = db.query(Manager).all()
        num_existing_managers = len(existing_manager)

        # add new manager
        new_manager = Manager(ssn=ssn, ownership=ownership)
        db.add(new_manager)

        # adjust ownership of existing managers
        if num_existing_managers > 0:
            adjustment = ownership / num_existing_managers
            for manager in existing_manager:
                manager.ownership -= adjustment
                if manager.ownership < 0:
                    manager.ownership = 0.0

        db.commit()
        return new_manager
    except Exception as e:
        print(f"Error adding manager in query: {e}")
        return None

# managers
    # employees
        # add employee
        # delete employee
        # change employee information - name, phone number, email, address
        # schedule barista shifts
            # confirm barista exists
            # if no start or end time passed, keep the same; else update
            # add days to table day
    # managing inventory
        # order inventory items
            # reduce coffee shop balance
            # add number of items to inventory
        # add new inventory item
        # delete inventory item
    # accounting reports
        # sales report
        # inventory report
        # balance report


# fetch baristas
# reduce inventory for each order
# fetch manager
# fetch customer orders
# create new customer order
# create new refill order
# order inventor
# add employee
# delete employee    

# create all queries required by the application 