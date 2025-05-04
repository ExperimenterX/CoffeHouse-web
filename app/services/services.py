# Combined service logic for all entities in services.py
from app.db.queries import (
    fetch_menu_items, fetch_baristas, fetch_managers, 
    add_manager, update_manager_ownership, delete_employee,
    add_employee, schedule_barista_shifts, change_employee_info,
    fetch_inventory, fetch_inventory_item, order_inventory_items,
    sales_report, refills_report, balance_report, sell_drinks,
    fetch_menu_item)
import re
from flask import jsonify
# from app.db import dbclient

class ServiceError(Exception):
    """Custom exception for service errors."""
    def __init__(self, message, details=None):
        super().__init__(message)
        self.details = details

##################################################
# get_menu_items()
#
# Returns a list of all menu items from 
# the database.
##################################################
def get_menu_items():
    """
    Fetch menu items from the database.
    """
    try:
        menu_items = fetch_menu_items()
        print(f"Fetched menu items: ", menu_items)
        return menu_items
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# get_inventory()
#
# Returns a list of all inventory items from
# the database.
##################################################
def get_inventory():
    """
    Fetch inventory from the database.
    """
    try:
        inventory = fetch_inventory()
        print(f"Fetched inventory: ", inventory)
        return inventory
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500
##################################################
# EMPLOYEE MANAGEMENT FUNCTIONS
##################################################

##################################################
# hire_employee(employee_data)
#
# Adds a new employee to the database.
# The employee data should be a dictionary
# containing the employee's information.
#
# Parameter:
#   - employee_data (dict): A dictionary containing 
#     the employee's information. Should include
#     'ssn', 'name', 'email', and 'salary'.
##################################################
def hire_employee(employee_data, isManager=False):
    """
    Add a new employee to the database.
    """
    try:
        # validate employee_data
        required_keys = ['ssn', 'name', 'email', 'salary',
                        'days_working', 'start_time', 'end_time']
        
        for key in required_keys:
            if key not in employee_data:
                raise ServiceError(f"Missing required key: {key}")

        # validate ssn format
        if not isinstance(employee_data['ssn'], str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', employee_data['ssn']):
            raise ServiceError("Invalid SSN format. Expected format: XXX-XX-XXXX")

        # validate name format
        if not isinstance(employee_data['name'], str) or not re.match(r'^[a-zA-Z\s]+$', employee_data['name']):
            raise ServiceError("Invalid name format. Name should only contain letters and spaces")

        # validate email format
        if not isinstance(employee_data['email'], str) or not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', employee_data['email']):
            raise ServiceError("Invalid email format")

        #validate salary format
        if not isinstance(employee_data['salary'], (int, float)) or employee_data['salary'] < 0:
            raise ServiceError("Invalid salary format. Salary must be a positive number")

        # validate days_working format
        if not isinstance(employee_data['days_working'], list):
            raise ServiceError("Invalid days_working format. Expected a list of strings")

        for day in employee_data['days_working']:
            if not isinstance(day, str) or day not in(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']):
                raise ServiceError(f"Invalid day format: {day}.")
            
        # validate start_time and end_time format
        time_format = r'^(0[0-9]|1[0-2]):[0-5][0-9] (AM|PM)$'
        if not isinstance(employee_data['start_time'], str) or not re.match(time_format, employee_data['start_time']):
            raise ServiceError("Invalid start_time format. Expected format: HH:MM AM/PM")
        if not isinstance(employee_data['end_time'], str) or not re.match(time_format, employee_data['end_time']):
            raise ServiceError("Invalid end_time format. Expected format: HH:MM AM/PM")

        # validate isManager format
        if not isinstance(isManager, bool):
            raise ServiceError("Invalid isManager format. isManager must be a boolean value")

        result = add_employee(employee_data)
        print(f"Added employee: ", result)
        if isManager:
            new_manager = add_manager(employee_data['ssn'])
            print(f"Added manager: ", new_manager)

            managers = fetch_managers()
            ownership = 100 / len(managers) if managers else 0
            update_manager_ownership(ownership)
            print(f"Updated manager ownership to {ownership}%")

        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# get_baristas()
#
# Returns a list of all baristas from
# the database.
##################################################
def get_baristas():
    """
    Fetch baristas from the database.
    """
    try:
        baristas = fetch_baristas()
        print(f"Fetched baristas: ",baristas)
        return baristas
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# get_managers()
#
# Returns a list of all managers from
# the database.
##################################################
def get_managers():
    """
    Fetch managers from the database.
    """
    try:
        managers = fetch_managers()
        print(f"Fetched managers: ",managers)
        return managers
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

###################################################
# fire_employee(ssn)
#
# Fires an employee by SSN.
# If the employee is a manager, updates the
# ownership of all managers to be equal.
###################################################
def fire_employee(ssn):
    """
    Fire an employee by SSN.
    """
    try:
        # validate ssn format
        if not isinstance(ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', ssn):
            raise ServiceError("Invalid SSN format. Expected format: XXX-XX-XXXX")

        managers = fetch_managers()
        isManager = any(manager['ssn'] == ssn for manager in managers)

        # db = next(dbclient.get_db())
        result = delete_employee(ssn)

        if isManager:
            managers = fetch_managers()
            ownership = 100 / len(managers) if managers else 0
            update_manager_ownership(ownership)

        print(f"Fired employee with SSN {ssn}: ",result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# update_schedule(ssn, start_time, end_time, days_working)
#
# Update the schedule of an employee by SSN.
#
# Parameters:
#   - ssn (str): The SSN of the employee.
#   - start_time (str): The start time of the shift.
#       Expected format: HH:MM AM/PM.
#   - end_time (str): The end time of the shift.
#       Expected format: HH:MM AM/PM.
#   - days_working (list): A list of days the employee
#       is working.
#
# Returns:
#   - True if the schedule was updated successfully
#   - False if not updated
#   - None if error occurred
##################################################

def update_schedule(ssn, start_time=None, end_time=None, days_working=None):
    """
    Update the schedule of an employee by SSN.
    """
    try:
        # validate ssn format
        if not isinstance(ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', ssn):
            raise ServiceError("Invalid SSN format. Expected format: XXX-XX-XXXX")

        # validate start_time and end_time format
        time_format = r'^(0[0-9]|1[0-2]):[0-5][0-9] (AM|PM)$'
        if start_time and not re.match(time_format, start_time):
            raise ServiceError("Invalid start_time format. Expected format: HH:MM AM/PM")
        if end_time and not re.match(time_format, end_time):
            raise ServiceError("Invalid end_time format. Expected format: HH:MM AM/PM")

        # validate days_working format
        if days_working and not isinstance(days_working, list):
            raise ServiceError("Invalid days_working format. Expected a list of strings")

        for day in days_working:
            if not isinstance(day, str) or day not in(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']):
                raise ServiceError(f"Invalid day format: {day}.")

        result = schedule_barista_shifts(ssn, start_time, end_time, days_working)
        print(f"Updated schedule for employee with SSN {ssn}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# update_info(ssn, name=None, email=None, salary=None)
#
# Update the information of an employee by SSN.
#
# Parameters:
#   - ssn (str): The SSN of the employee.
#   - name (str): The name of the employee.
#   - email (str): The email of the employee.
#   - salary (float): The salary of the employee.
#
# Returns:
#   - True if the information was updated successfully
#   - False if not updated
#   - None if error occurred
##################################################
def update_employee_info(ssn, name=None, email=None, salary=None):
    """
    Update the information of an employee by SSN.
    """
    # validate ssn format
    if not isinstance(ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', ssn):
        raise ServiceError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    # validate name format
    if name and (not isinstance(name, str) or not re.match(r'^[a-zA-Z\s]+$', name)):
        raise ServiceError("Invalid name format. Name should only contain letters and spaces")

    # validate email format
    if email and (not isinstance(email, str) or not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email)):
        raise ServiceError("Invalid email format")

    # validate salary format
    if salary and (not isinstance(salary, (int, float)) or salary < 0):
        raise ServiceError("Invalid salary format. Salary must be a positive number")

    try:
        result = change_employee_info(ssn, name, email, salary)
        print(f"Updated info for employee with SSN {ssn}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# INVENTORY MANAGEMENT FUNCTIONS
##################################################

##################################################
# refill(manager_ssn, items)
#
# Refill an inventory item.
#
# Parameters:
#   - manager_ssn (str): The SSN of the manager.
#   - items (list): A list of dictionaries containing
#     the item ID and quantity to refill.
#     Example: [{'item_id': 'item1', 'quantity': 10}, {'item_id': 'item2', 'quantity': 5}]
#
# Returns:
#   - True if the refill was successful
#   - False if not successful
#   - None if error occurred
##################################################
def refill(manager_ssn, items):
    """
    Refill an inventory item.
    """
    try:
        # validate manager_ssn format
        if not isinstance(manager_ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', manager_ssn):
            raise ServiceError("Invalid SSN format. Expected format: XXX-XX-XXXX")

        # validate items format
        if not isinstance(items, list) or not all(
            isinstance(item, dict) and 
                'item_id' in item and 
                'quantity' in item 
            for item in items
        ):
            raise ServiceError("Invalid items format. Expected a list of item IDs and quantities.")

        for item_id in items:
            if not isinstance(item_id, str):
                raise ServiceError("Invalid item_id format. Expected a string.")
        for quantity in items:
            if not isinstance(quantity, int) or quantity <= 0:
                raise ServiceError("Invalid quantity format. Expected a positive integer")

        total_price = 0
        for item in items:
            item_id = item['item_id']
            quantity = item['quantity']
            # Fetch the price of the item from the database
            item_data = fetch_inventory_item(item_id)
            if not item_data:
                raise ServiceError(f"Item with ID {item_id} not found in inventory")
            price = item_data['price']
            total_price += price * quantity

        result = order_inventory_items(manager_ssn, items, total_price)
        print(f"Refilled item with ID {item_id}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# get_inventory_item(item_id)
#
# Returns an inventory item by ID.
#
# Parameters:
#   - item_id (str): The ID of the inventory item.
#     Example: 'item1'
#
# Returns:
#   - The inventory item if found
#   - None if not found
#   - None if error occurred
##################################################

def get_inventory_item(item_id):
    """
    Fetch an inventory item by ID.
    """
    try:
        # validate item_id format
        if not isinstance(item_id, str):
            raise ServiceError("Invalid item_id format. Expected a positive integer")

        result = fetch_inventory_item(item_id)
        print(f"Fetched inventory item with ID {item_id}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################
# ACCOUNTING RECORD FUNCTIONS
##################################################

##################################################
# sales_report(start_date, end_date, isVerbose=True)
#
# Generates a sales report for a given date range.
# The report includes the total sales amount and
# the number of items sold.
#
# Parameters:
#   - start_date (str): The start date of the report.
#       Expected format: YYYY-MM-DD.
#   - end_date (str): The end date of the report.
#       Expected format: YYYY-MM-DD.
#   - isVerbose (bool): If True, prints the full report.
#       If False, prints a simple report.
#       Default is True.
#
# Returns:
#   - if isVerbose is True:
#       A dictionary containing the total sales amount,
#       the number of items sold, and a list of sales records.
#   - if isVerbose is False:
#       A string which contains the total sales amount and
#       the number of items sold.
#   - None if error occurred
##################################################
def run_sales_report(start_date, end_date, isVerbose=True):
    """
    Generate a sales report for a given date range.
    """
    try:
        # Validate date formats
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, start_date):
            raise ServiceError("Invalid start_date format. Expected format: YYYY-MM-DD.")
        if not re.match(date_pattern, end_date):
            raise ServiceError("Invalid end_date format. Expected format: YYYY-MM-DD.")

        # Validate date range
        if start_date > end_date:
            raise ServiceError("start_date must be less than or equal to end_date.")

        # Validate isVerbose format
        if not isinstance(isVerbose, bool):
            raise ServiceError("Invalid isVerbose format. isVerbose must be a boolean value")

        result = sales_report(start_date, end_date, isVerbose)
        print(f"Generated sales report from {start_date} to {end_date}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

###################################################
# refills_report(start_date, end_date, isVerbose=True)
#
# Generates a refills report for a given date range.
# The report includes the total refills amount and
# the number of items refilled.
#
# Parameters:
#   - start_date (str): The start date of the report.
#       Expected format: YYYY-MM-DD.
#   - end_date (str): The end date of the report.
#       Expected format: YYYY-MM-DD.
#   - isVerbose (bool): If True, prints the full report.
#       If False, prints a simple report.
#       Default is True.
#
# Returns:
#   - if isVerbose is True:
#       A dictionary containing the total refills amount,
#       the number of items refilled, and a list of refills records.
#   - if isVerbose is False:
#       A string which contains the total expenses and
#       the number of refill orders placed.
#   - None if error occurred
def get_refills_reports(start_date, end_date, isVerbose=True):
    """
    Generate a refills report for a given date range.
    """
    try:
        # Validate date formats
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, start_date):
            raise ServiceError("Invalid start_date format. Expected format: YYYY-MM-DD.")
        if not re.match(date_pattern, end_date):
            raise ServiceError("Invalid end_date format. Expected format: YYYY-MM-DD.")

        # Validate date range
        if start_date > end_date:
            raise ServiceError("start_date must be less than or equal to end_date.")

        # Validate isVerbose format
        if not isinstance(isVerbose, bool):
            raise ServiceError("Invalid isVerbose format. isVerbose must be a boolean value")

        result = refills_report(start_date, end_date, isVerbose)
        print(f"Generated refills report from {start_date} to {end_date}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

####################################################
# balance_report(start_date, end_date, isVerbose=True)
#
# Generates a balance report for a given date range.
# The report includes the total balance amount and
# both the number of items sold and the number of
# refill orders placed.
#
# Parameters:
#   - start_date (str): The start date of the report.
#       Expected format: YYYY-MM-DD.
#   - end_date (str): The end date of the report.
#       Expected format: YYYY-MM-DD.
#   - isVerbose (bool): If True, prints the full report.
#       If False, prints a simple report.
#       Default is True.
#
# Returns:
#   - if isVerbose is True:
#       A dictionary containing the total balance
#       amount, the number of items sold, the number 
#       of refill orders placed, and a list of sales 
#       and refills records.
#   - if isVerbose is False:
#       A string which contains the total balance 
#       amount, the number of items sold, and the 
#       number of refill orders placed.
#   - None if error occurred
####################################################
def get_balance_report(start_date, end_date, isVerbose=True):
    """
    Generate a balance report for a given date range.
    """

    try:
        # Validate date formats
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, start_date):
            raise ServiceError("Invalid start_date format. Expected format: YYYY-MM-DD.")
        if not re.match(date_pattern, end_date):
            raise ServiceError("Invalid end_date format. Expected format: YYYY-MM-DD.")

        # Validate date range
        if start_date > end_date:
            raise ServiceError("start_date must be less than or equal to end_date.")

        # Validate isVerbose format
        if not isinstance(isVerbose, bool):
            raise ServiceError("Invalid isVerbose format. isVerbose must be a boolean value")

        result = balance_report(start_date, end_date, isVerbose)
        print(f"Generated balance report from {start_date} to {end_date}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500

##################################################

def place_customer_orders(barista_ssn, payment_method, order_data):
    """
    Place customer orders.
    """
    try:
        # validate barista_ssn format
        if not isinstance(barista_ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', barista_ssn):
            raise ServiceError("Invalid SSN format. Expected format: XXX-XX-XXXX")

        # validate payment_method format
        if payment_method not in ["Cash", "Card"]:
            raise ServiceError("Invalid payment_method format. Expected 'Cash' or 'Card'")

        # validate order_data format
        if not isinstance(order_data, list) or not all(
            isinstance(item, dict) and 
                'menu_item' in item and 
                'quantity' in item 
            for item in order_data
        ):
            raise ServiceError("Invalid order_data format. Expected a list of item IDs and quantities.")

        for menu_item in order_data:
            if not isinstance(menu_item, str):
                raise ServiceError("Invalid item_id format. Expected a string.")
        for quantity in order_data:
            if not isinstance(quantity, int) or quantity <= 0:
                raise ServiceError("Invalid quantity format. Expected a positive integer")

        total_price = 0
        for item in order_data:
            menu_item = item['menu_item']
            quantity = item['quantity']
            
            # Fetch the price of the item from the database
            item_data = fetch_menu_item(menu_item)
            if not item_data:
                raise ServiceError(f"Item with ID {menu_item} not found in menu")
            
            price = item_data['price']
            total_price += price * quantity

        result = sell_drinks(barista_ssn, payment_method, order_data, total_price)
        print(f"Placed customer orders by barista with SSN {barista_ssn}: ", result)
        return result
    except ServiceError as e:
        return jsonify({"error": str(e), "details": e.details}), 400
    except Exception as e:
        return jsonify({"error": "An unexpected error occurred", "details": str(e)}), 500
