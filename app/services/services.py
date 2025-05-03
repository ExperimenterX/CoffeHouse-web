# Combined service logic for all entities in services.py
from app.db.queries import (
    fetch_menu_items, fetch_baristas, fetch_managers, 
    add_manager, update_manager_ownership, delete_employee,
    add_employee)
import re
# from app.db import dbclient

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
    except Exception as e:
        print(f"Error fetching menu items: {e}")
        return None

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

    # validate employee_data
    required_keys = ['ssn', 'name', 'email', 'salary',
                     'days_working', 'start_time', 'end_time']
    
    for key in required_keys:
        if key not in employee_data:
            raise ValueError(f"Missing required key: {key}")

    # validate ssn format
    if not isinstance(employee_data['ssn'], str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', employee_data['ssn']):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    # validate name format
    if not isinstance(employee_data['name'], str) or not re.match(r'^[a-zA-Z\s]+$', employee_data['name']):
        raise ValueError("Invalid name format. Name should only contain letters and spaces")

    # validate email format
    if not isinstance(employee_data['email'], str) or not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', employee_data['email']):
        raise ValueError("Invalid email format")

    #validate salary format
    if not isinstance(employee_data['salary'], (int, float)) or employee_data['salary'] < 0:
        raise ValueError("Invalid salary format. Salary must be a positive number")

    # validate days_working format
    if not isinstance(employee_data['days_working'], list):
        raise ValueError("Invalid days_working format. Expected a list of strings")

    for day in employee_data['days_working']:
        if not isinstance(day, str) or day not in(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']):
            raise ValueError(f"Invalid day format: {day}.")
        
    # validate start_time and end_time format
    time_format = r'^(0[0-9]|1[0-2]):[0-5][0-9] (AM|PM)$'
    if not isinstance(employee_data['start_time'], str) or not re.match(time_format, employee_data['start_time']):
        raise ValueError("Invalid start_time format. Expected format: HH:MM AM/PM")
    if not isinstance(employee_data['end_time'], str) or not re.match(time_format, employee_data['end_time']):
        raise ValueError("Invalid end_time format. Expected format: HH:MM AM/PM")

    # validate isManager format
    if not isinstance(isManager, bool):
        raise ValueError("Invalid isManager format. isManager must be a boolean value")

    try:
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
    except Exception as e:
        print(f"Error adding employee: {e}")
        return None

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
    except Exception as e:
        print(f"Error fetching baristas: {e}")
        return None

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
    except Exception as e:
        print(f"Error fetching managers: {e}")
        return None    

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

    managers = fetch_managers()
    isManager = any(manager['ssn'] == ssn for manager in managers)

    try:
        # db = next(dbclient.get_db())
        result = delete_employee(ssn)

        if isManager:
            managers = fetch_managers()
            ownership = 100 / len(managers) if managers else 0
            update_manager_ownership(ownership)

        print(f"Fired employee with SSN {ssn}: ",result)
        return result
    except Exception as e:
        print(f"Error firing employee with SSN {ssn}: {e}")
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