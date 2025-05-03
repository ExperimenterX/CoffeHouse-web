# from dbclient import db_client
import re
from app.db.models.models import MenuItem, Employee, Barista, Manager, Day, Inventory, Transactions, RecipeIngredients
from app.db.dbclient import get_db

##################################################
# fetch_menu_items()
#
# Returns all menu items from the database.
# Returns None if there is an error in the query.
##################################################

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

##################################################
# EMPLOYEE MANAGEMENT
##################################################

##################################################
# add_employee(employee_data)
# Adds employee to the database.
# Also adds employee to the barista table.
#
# Parameter:
#   employee_data should be a dictionary containing 
#       employee details
#       e.g., {ssn, name, email, salary}
#
# Returns the new employee object if added successfully.
# Returns None if there was an error in the query.
##################################################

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
##################################################
# add_manager(ssn)
#
# Adds a new manager to the database.
# Also adjusts the ownership of all managers to be equal.
# If there are no managers, ownership is set to 0.
#
# Parameter:
#   ssn should be a string in the format XXX-XX-XXXX.
#
# Returns the new manager object if added successfully.
# Returns None if there was an error in the query.
##################################################

def add_manager(ssn):
    """
    Add a new manager to the database.
    """
    # validate ssn format
    if not isinstance('ssn', str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', 'ssn'):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    try:
        db = next(get_db())

        # add new manager
        new_manager = Manager(ssn=ssn)
        db.add(new_manager)

        # adjust ownership of managers
        # equal ownership among all managers
        # if no managers, ownership is 0
        managers = db.query(Manager).all()
        ownership = 100 / len(managers) if managers else 0
        for manager in managers:
            manager.ownership = ownership

        db.commit()
        return new_manager
    except Exception as e:
        print(f"Error adding manager in query: {e}")
        return None

##################################################
# delete_employee(ssn)
#
# Deletes an employee from the database.
# Cascades delete from barista and manager tables.
# Also adjusts the ownership of all managers to be equal.
# If there are no managers, ownership is set to 0.
#
# Parameter:
#   ssn should be a string in the format XXX-XX-XXXX.
#
# Returns True if the employee was deleted successfully.
# Returns False if there was an error in the query.
##################################################
def delete_employee(ssn):
    """
    Delete an employee from the database.
    """
    # validate ssn format
    if not isinstance(ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', ssn):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    try:
        db = next(get_db())

        # delete employee from employee table
        # will cascade delete from barista and manager tables due to foreign key constraints
        db.query(Employee).filter(Employee.ssn == ssn).delete()

        # ensure total manager ownership is 100%
        managers = db.query(Manager).all()
        ownership = 100 / len(managers) if managers else 0
        for manager in managers:
            manager.ownership = ownership

        db.commit()
        return True
    except Exception as e:
        print(f"Error deleting employee in query: {e}")
        return False

##################################################
# schedule_barista_shifts(ssn, start_time, end_time, days)
# 
# Schedules barista shifts in the database.
#
# Parameters:
#   ssn should be a string in the format XXX-XX-XXXX.
#   start_time should be a string in the format HH:MM:SS.
#   end_time should be a string in the format HH:MM:SS.
#   days should be a list of strings representing the days of the week. 
# 
##################################################    
def schedule_barista_shifts(ssn, start_time=None, end_time=None, days=None):
    """
    Schedule barista shifts in the database.
    """
    # validate ssn format
    if not isinstance(ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', ssn):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    try:
        db = next(get_db())

        # check if barista exists
        barista = db.query(Barista).filter(Barista.ssn == ssn).first()
        if not barista:
            raise ValueError("Barista does not exist")

        # Ensure that if the barista has no shifts scheduled, start_time, end_time, and days cannot be None
        if not barista.start_time and not barista.end_time and not db.query(Day).filter(Day.barista_ssn == ssn).first():
            if not start_time or not end_time or not days:
                raise ValueError("Barista has no shifts scheduled. Start time, end time, and days cannot be None.")

        # update start and end time if provided
        if start_time:
            barista.start_time = start_time
        if end_time:
            barista.end_time = end_time

        # update days if provided
        if days:
            for day in days:
                db.query(Day).filter(Day.barista_ssn == ssn).filter(Day.day == day).update({"day": day})

        db.commit()
        return True
    except Exception as e:
        print(f"Error scheduling barista shifts in query: {e}")
        return False

##################################################
# change_employee_info(ssn, name, email, salary)
#
# Changes employee information in the database.
#
# Parameters:
#   ssn should be a string in the format XXX-XX-XXXX.
#   name should be a string.
#   email should be a string in the format name@website.com
#   salary should be a float or int.
# 
# Returns True if the employee information was changed successfully.
# Returns False if there was an error in the query.
################################################## 
def change_employee_info(ssn, name=None, email=None, salary=None):
    """
    Change employee information in the database.
    """
    # validate ssn format
    if not isinstance(ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', ssn):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    try:
        db = next(get_db())

        # fetch employee
        employee = db.query(Employee).filter(Employee.ssn == ssn).first()
        if not employee:
            raise ValueError("Employee does not exist in database")

        # update employee information
        if name:
            employee.name = name
        if email:
            employee.email = email
        if salary:
            employee.salary = salary

        db.commit()
        return True
    except Exception as e:
        print(f"Error changing employee information in query: {e}")
        return False

##################################################
# INVENTORY MANAGEMENT
##################################################

##################################################
# order_inventory_items(item_id, quantity, total_price)
#
# Orders inventory items from the database.
# Reduces the coffee shop balance by the total price.
# Also ensures the coffee shop has enough balance to complete the order.
# Adds the number of items to the inventory.
#
# Parameters:
#   item_id should be a string.
#   quantity should be an int.
#   total_price should be a float or int.
#
# Returns True if the inventory items were ordered successfully.
# Returns False if there was an error in the query.
##################################################
def order_inventory_items(item_id, quantity, total_price):
    """
    Order inventory items from the database.
    """
    # validate item_id format
    if not isinstance(item_id, str):
        raise ValueError("Invalid item ID format.")

    # validate quantity format
    if not isinstance(quantity, int) or quantity <= 0:
        raise ValueError("Invalid quantity format. Quantity must be a positive integer")

    # validate total_price format
    if not isinstance(total_price, (int, float)) or total_price <= 0:
        raise ValueError("Invalid total price format. Total price must be a positive number")

    try:
        db = next(get_db())

        # fetch inventory item
        inventory_item = db.query(Inventory).filter(Inventory.name == item_id).first()
        if not inventory_item:
            raise ValueError("Inventory item does not exist in database")

        # reduce coffee shop balance
        balance = db.query(Transactions).filter(Transactions.type == "balance").first()
        if not balance or balance.balance < total_price:
            raise ValueError("Insufficient balance to complete order")
        balance.balance -= total_price

        # add number of items to inventory
        inventory_item.stock_quantity += quantity

        db.commit()
        return True
    except Exception as e:
        print(f"Error ordering inventory items in query: {e}")
        return False

##################################################
# add_inventory_item(item_name, unit, price, initial_stock=0)
#
# Adds a new inventory item to the database.
# Also checks if the item already exists in the database.
#
# Parameters:
#   item_name should be a string and cannot be empty or null.
#   unit should be a string and cannot be null.
#   price should be a float or int and must be greater than 0.
#   initial_stock should be a non-negative int and defaults to 0.
#
# Returns: True if the item was added successfully.
#          False if there was an error in the query.
##################################################
def add_inventory_item(item_name, unit, price, initial_stock=0):
    # Validate item_name
    if not item_name or not isinstance(item_name, str):
        raise ValueError("Invalid item name. Item name cannot be null or empty.")

    # Validate unit
    if not unit or not isinstance(unit, str):
        raise ValueError("Invalid unit. Unit cannot be null.")

    # Validate price
    if not isinstance(price, (int, float)) or price <= 0:
        raise ValueError("Invalid price. Price must be a number greater than 0.")

    # Validate initial_stock
    if not isinstance(initial_stock, int) or initial_stock < 0:
        raise ValueError("Invalid initial stock. Initial stock must be a non-negative integer.")

    try:
        db = next(get_db())

        # Check if the item already exists in the database
        existing_item = db.query(Inventory).filter(Inventory.name == item_name).first()
        if existing_item:
            raise ValueError(f"Inventory item '{item_name}' already exists in the database.\n" + 
                             "Database record for this item:\n" +
                             f"Name: {existing_item.name}, Unit: {existing_item.unit}, Price: {existing_item.price}, Stock Quantity: {existing_item.stock_quantity}")

        # Add the new inventory item
        new_item = Inventory(
            name=item_name,
            unit=unit,
            price=price,
            stock_quantity=initial_stock
        )
        db.add(new_item)

        # Commit the changes
        db.commit()
        return True
    except Exception as e:
        print(f"Error adding inventory item in query: {e}")
        return False

##################################################
# delete_inventory_item(item_name)
# Delete an inventory item from the database.
# 
# Parameters:
#    - item_name: The name of the inventory item to delete.
# 
# Returns:
#    - True if the item was deleted successfully.
#    - False if there was an error in the query.
##################################################
def delete_inventory_item(item_name):
    """
    Delete an inventory item from the database.
    """
    # Validate item_name
    if not item_name or not isinstance(item_name, str):
        raise ValueError("Invalid item name. Item name cannot be null or empty.")

    try:
        db = next(get_db())

        # Check if the item exists in the database
        inventory_item = db.query(Inventory).filter(Inventory.name == item_name).first()
        if not inventory_item:
            raise ValueError(f"Inventory item '{item_name}' does not exist in the database.")

        # Check if the item is used in any recipes
        recipe_usage = db.query(RecipeIngredients).filter(RecipeIngredients.inventory_name == item_name).first()
        if recipe_usage:
            raise ValueError(f"Inventory item '{item_name}' is currently used in a recipe and cannot be deleted.")

        # Check if the stock quantity is 0
        if inventory_item.stock_quantity > 0:
            raise ValueError(f"Inventory item '{item_name}' still has stock remaining and cannot be deleted.")

        # Delete the inventory item
        db.delete(inventory_item)

        # Commit the changes
        db.commit()
        return True
    except Exception as e:
        print(f"Error deleting inventory item in query: {e}")
        return False

# managers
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