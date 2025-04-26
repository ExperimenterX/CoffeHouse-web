# from dbclient import db_client
import re
from app.db.models.models import MenuItem, Employee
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

def add_employee(employee_data, is_manager=False):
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
        new_employee = Employee(**employee_data)
        db.add(new_employee)
        # add employee to barista table; also manager if manager
        db.commit()
        return new_employee
    except Exception as e:
        print(f"Error adding employee in query: {e}")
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