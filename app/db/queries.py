# from dbclient import db_client
import re
from app.db.models.models import (
    # Employee
    Employee, Barista, Manager, Day,
    # Inventory
    MenuItem, Inventory, RecipeIngredients,
    # Finances
    Transactions,  Order, Refill, Restocks, RefillUpdate)
from app.db.dbclient import get_db
from sqlalchemy import func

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
# fetch_inventory()
#
# Returns all inventory items from the database.
# Returns None if there is an error in the query.
##################################################
def fetch_inventory():
    """
    Fetch inventory items from the database.
    """
    try:
        db = next(get_db())
        # query = db.query(Inventory).all()
        return db.query(Inventory).all()
    except Exception as e:
        print(f"Error fetching inventory items in query: {e}")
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
#   employee_data should be a dictionary 
#       containing employee details
#       e.g., {ssn, name, email, salary}
#
# Returns the new employee object 
#   if added successfully.
# Returns None if there was an error in the query.
##################################################
def add_employee(employee_data):
    """
    Add a new employee to the database.
    """
    try:
        db = next(get_db())

        # Add the employee to the employee table
        employee_table = {
            'ssn': employee_data['ssn'],
            'name': employee_data['name'],
            'email': employee_data['email'],
            'salary': employee_data['salary']
        }
        new_employee = Employee(**employee_table)
        db.add(new_employee)

        barista_table = {
            'ssn': employee_data['ssn'],
            'start_time': employee_data['start_time'],
            'end_time': employee_data['end_time']
        }
        # Add employee to the barista table
        new_barista = Barista(**barista_table)
        db.add(new_barista)

        for day in employee_data['days_working']:
            new_day = Day(barista_ssn=employee_data['ssn'], day=day)
            db.add(new_day)

        db.commit()
        return new_employee
    except Exception as e:
        print(f"Error adding employee in query: {e}")
        return None

##################################################
# add_manager(ssn)
#
# Adds a new manager to the database.
#
# Parameter:
#   ssn should be a string in 
#       the format XXX-XX-XXXX.
#
# Returns the new manager object if 
#         added successfully.
# Returns None if there was an error in the query.
##################################################
def add_manager(ssn):
    """
    Add a new manager to the database.
    """
    try:
        db = next(get_db())

        # add new manager
        new_manager = Manager(ssn=ssn)
        db.add(new_manager)

        db.commit()
        return new_manager
    except Exception as e:
        print(f"Error adding manager in query: {e}")
        return None

##################################################
# fetch_managers()
# 
# Returns a list of all managers from
# the database.
# Returns None if there is an error in the query.
##################################################    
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

###################################################
# update_manager_ownership(ownership)
#
# Updates the ownership percentage of all managers 
# in the database to be equal.
#
# Parameter:
#   ownership should be a float or int.
#
# Returns True if the ownership was 
#   updated successfully.
# Returns False if there was an error 
#   in the query.
###################################################
def update_manager_ownership(ownership):
    """
    Update manager ownership in the database.
    """
    try:
        db = next(get_db())

        managers = db.query(Manager).all()
        for manager in managers:
            manager.ownership = ownership

        db.commit()
    except Exception as e:
        print(f"Error updating manager ownership in query: {e}")

##################################################
# fetch_baristas()
#
# Returns a list of all baristas from
# the database.
# Returns None if there is an error in the query.
##################################################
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

##################################################
# delete_employee(ssn)
#
# Deletes an employee from the database.
# Cascades delete from barista and manager tables.
#
# Parameter:
#   ssn should be a string in 
#       the format XXX-XX-XXXX.
#
# Returns True if the employee was 
#              deleted successfully.
# Returns False if there was an error 
#               in the query.
##################################################
def delete_employee(ssn):
    """
    Delete an employee from the database.
    """
    try:
        db = next(get_db())

        # delete employee from employee table
        # will cascade delete from barista and manager tables due to foreign key constraints
        db.query(Employee).filter(Employee.ssn == ssn).delete()

        db.commit()
        return True
    except Exception as e:
        print(f"Error deleting employee in query: {e}")
        return False

def fetch_one_manager(ssn):
    """
    Fetch a single manager from the database.
    """
    # validate ssn format
    if not isinstance(ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', ssn):
        raise ValueError("Invalid SSN format. Expected format: XXX-XX-XXXX")

    try:
        db = next(get_db())
        # query = db.query(Manager).filter(Manager.ssn == ssn).first()
        result = db.query(
            Employee.name,
            Employee.ssn,
            Manager.ownership
        ).join(Manager, Employee.ssn == Manager.ssn).filter(Manager.ssn == ssn).first()
        return result
    except Exception as e:
        print(f"Error fetching manager in query: {e}")
        return None

##################################################
# schedule_barista_shifts(ssn, start_time, end_time, days)
# 
# Schedules barista shifts in the database.
#
# Parameters:
#   ssn should be a string in the 
#       format XXX-XX-XXXX.
#   start_time should be a string in the 
#              format HH:MM:SS.
#   end_time should be a string in the 
#            format HH:MM:SS.
#   days should be a list of strings representing 
#        the days of the week. 
# 
# Returns:
#    - True if the shifts were 
#           scheduled successfully.
#    - False if there was an error in the query.
##################################################    
def schedule_barista_shifts(ssn, start_time=None, end_time=None, days=None):
    """
    Schedule barista shifts in the database.
    """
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
#   ssn should be a string in the 
#       format XXX-XX-XXXX.
#   name should be a string.
#   email should be a string in the 
#         format name@website.com
#   salary should be a float or int.
# 
# Returns True if the employee information 
#              was changed successfully.
# Returns False if there was an error in the query.
################################################## 
def change_employee_info(ssn, name=None, email=None, salary=None):
    """
    Change employee information in the database.
    """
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
# Also ensures the coffee shop has enough balance 
# to complete the order. Adds the number of items
# to the inventory.
#
# Parameters:
#   item_id should be a string.
#   quantity should be an int.
#   total_price should be a float or int.
#
# Returns True if the inventory items 
#              were ordered successfully.
# Returns False if there was an error in the query.
##################################################
def order_inventory_items(manager_ssn, items, total_price):
    """
    Order inventory items from the database.
    """
    try:
        db = next(get_db())

        updated_balance = db.query(Transactions).filter().first().balance - total_price
        if updated_balance < 0:
            raise ValueError("Insufficient balance to complete order")

        # create new transactions record
        new_transaction = Transactions(
            type="refill",
            timestamp=func.now(),
            balance=updated_balance
        )
        db.add(new_transaction)
        transaction_id = new_transaction.trans_id

        # create new refill record
        new_refill = Refill(
            timestamp=func.now(),
            total_amt=total_price,
            placed_by=manager_ssn
        )
        db.add(new_refill)
        refill_id = new_refill.refill_id

        new_refill_update = RefillUpdate(
            trans_id = transaction_id,
            refill_id = refill_id
        )
        db.add(new_refill_update)

        for item in items:
            # check if item exists in inventory
            inventory_item = db.query(Inventory).filter(Inventory.name == item["item_id"]).first()
            if not inventory_item:
                raise ValueError(f"Inventory item '{item['item_id']}' does not exist.")

            # update stock
            inventory_item.stock_quantity += item["quantity"]
            db.update(Inventory).where(Inventory.name == item["item_id"]).values(stock_quantity=inventory_item.stock_quantity)

            # create new restock record
            new_restock = Restocks(
                inventory_name=item["item_id"],
                refill_id=new_refill.refill_id,
                refill_quant=item["quantity"]
            )
            db.add(new_restock)

        db.commit()
        return True
    except Exception as e:
        print(f"Error ordering inventory items in query: {e}")
        return False

def fetch_inventory_item(item_id):
    """
    Fetch a single inventory item from the database.
    """
    try:
        db = next(get_db())
        # query = db.query(Inventory).filter(Inventory.name == item_id).first()
        return db.query(Inventory).filter(Inventory.name == item_id).first()
    except Exception as e:
        print(f"Error fetching inventory item in query: {e}")
        return None

##################################################
# add_inventory_item(item_name, unit, price, initial_stock=0)
#
# Adds a new inventory item to the database.
# Also checks if the item already exists in the database.
#
# Parameters:
#   item_name should be a string and cannot 
#       be empty or null.
#   unit should be a string and cannot be null.
#   price should be a float or int and must be 
#       greater than 0.
#   initial_stock should be a non-negative int 
#       and defaults to 0.
#
# Returns: True if the item was added successfully.
#          False if there was an error in the query.
##################################################
def add_inventory_item(item_name, unit, price, initial_stock=0):
    """
    Add a new inventory item to the database.
    """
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
#    - item_name: The name of the inventory item 
#                 to delete.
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

##################################################
# ACCOUNTING REPORTS
##################################################

##################################################
# Generate a sales report for a given date range.
# The report can be either detailed (verbose) 
# or simple.
#
# Parameters:
#    - start_date: The start date of the report 
#                  (format: YYYY-MM-DD).
#    - end_date: The end date of the report 
#                (format: YYYY-MM-DD).
#    - is_verbose: 
#           - If True, returns a detailed list 
#             of transactions.
#           - If False, returns the total revenue.
#
# Returns:
#    - A list of transactions (verbose) or the 
#      total revenue (simple).
#    - An empty list (verbose) or 0 (simple) if 
#      no transactions are found.
##################################################
def sales_report(start_date, end_date, is_verbose=True):
    """
    Generate a sales report for a given date range.
    """
    # Validate date formats
    date_pattern = r'^\d{4}-\d{2}-\d{2}$'
    if not re.match(date_pattern, start_date):
        raise ValueError("Invalid start_date format. Expected format: YYYY-MM-DD.")
    if not re.match(date_pattern, end_date):
        raise ValueError("Invalid end_date format. Expected format: YYYY-MM-DD.")

    # Validate date range
    if start_date > end_date:
        raise ValueError("start_date must be less than or equal to end_date.")

    # Validate is_verbose
    if not isinstance(is_verbose, bool):
        raise ValueError("is_verbose must be a boolean.")

    try:
        db = next(get_db())

        # Query transactions within the date range
        sales = db.query(Order).filter(
            Order.timestamp >= start_date,
            Order.timestamp <= end_date
        ).all()

        if not sales:
            return [] if is_verbose else 0

        if is_verbose:
            # Return a detailed list of transactions
            return [
                {
                    "id": sales.id,
                    "timestamp": sales.timestamp,
                    "total_amt": sales.total_amt,
                    "payment_method": sales.payment_method,
                    "prepared_by": sales.prepared_by
                }
                for sale in sales
            ]
        else:
            # Return the total revenue
            return sum(sale.total_amt for sale in sales)
    except Exception as e:
        print(f"Error generating sales report in query: {e}")
        return [] if is_verbose else 0

##################################################
# Generate an report of restock orders for a given date range.
# The report can be either detailed (verbose)
# or simple.
#
# Parameters:
#    - start_date: The start date of the report
#                  (format: YYYY-MM-DD).
#    - end_date: The end date of the report
#                (format: YYYY-MM-DD).
#    - is_verbose:
#           - If True, returns a detailed list
#             of transactions.
#           - If False, returns the total amount
#             spent on restock orders at end 
#             of date range.
#
##################################################
def restocks_report(start_date, end_date, is_verbose=True):
    """
    Generate a report of restock orders for a given date range.
    """
    # Validate date formats
    date_pattern = r'^\d{4}-\d{2}-\d{2}$'
    if not re.match(date_pattern, start_date):
        raise ValueError("Invalid start_date format. Expected format: YYYY-MM-DD.")
    if not re.match(date_pattern, end_date):
        raise ValueError("Invalid end_date format. Expected format: YYYY-MM-DD.")

    # Validate date range
    if start_date > end_date:
        raise ValueError("start_date must be less than or equal to end_date.")

    # Validate is_verbose
    if not isinstance(is_verbose, bool):
        raise ValueError("is_verbose must be a boolean.")

    try:
        db = next(get_db())

        # Query transactions within the date range
        restocks = db.query(Refill).filter(
            Refill.timestamp >= start_date,
            Refill.timestamp <= end_date
        ).all()

        if not restocks:
            return [] if is_verbose else 0

        if is_verbose:
            # Return a detailed list of transactions
            return [
                {
                    "id": restocks.id,
                    "timestamp": restocks.timestamp,
                    "total_amt": restocks.total_amt,
                    "prepared_by": restocks.placed_by
                }
                for restock in restocks
            ]
        else:
            # Return the total revenue
            return sum(restocks.total_amt for restock in restocks)
    except Exception as e:
        print(f"Error generating sales report in query: {e}")
        return [] if is_verbose else 0

##################################################
# Generate a balance report for a given date range.
#
# Parameters:
#    - start_date: The start date of the report 
#                  (format: YYYY-MM-DD).
#    - end_date: The end date of the report 
#                (format: YYYY-MM-DD).
#    - is_verbose: 
#       - If True, returns a combined detailed 
#         list of sales and restocks.
#       - If False, returns the total balance at 
#         the end of the date range.
#
# Returns:
#    - A combined detailed list of sales and 
#      refills (verbose).
#    - The total balance at the end of the 
#      date range (simple).
#    - An empty list (verbose) or 0 (simple) 
#      if no data is found in the given date range.
##################################################

def balance_report(start_date, end_date, is_verbose=True):
    """
    Generate a balance report for a given date range.
    """
    # Validate date formats
    date_pattern = r'^\d{4}-\d{2}-\d{2}$'
    if not re.match(date_pattern, start_date):
        raise ValueError("Invalid start_date format. Expected format: YYYY-MM-DD.")
    if not re.match(date_pattern, end_date):
        raise ValueError("Invalid end_date format. Expected format: YYYY-MM-DD.")

    # Validate date range
    if start_date > end_date:
        raise ValueError("start_date must be less than or equal to end_date.")

    # Validate is_verbose
    if not isinstance(is_verbose, bool):
        raise ValueError("is_verbose must be a boolean.")

    try:
        db = next(get_db())

        if is_verbose:
            # Fetch sales report
            sales = db.query(
                Order.id.label("id"),
                Order.timestamp.label("timestamp"),
                Order.total_amt.label("total_amt"),
                Transactions.balance.label("balance")
            ).join(
                Transactions, 
                (Order.timestamp == Transactions.timestamp) & (Transactions.type == "order")
            ).filter(
                Order.timestamp >= start_date,
                Order.timestamp <= end_date
            ).all()

            # Fetch restocks report
            restocks = db.query(
                Refill.id.label("id"),
                Refill.timestamp.label("timestamp"),
                Refill.total_amt.label("total_amt"),
                Transactions.balance.label("balance")
            ).join(
                Transactions, 
                (Refill.timestamp == Transactions.timestamp) & (Transactions.type == "refill")
            ).filter(
                Refill.timestamp >= start_date,
                Refill.timestamp <= end_date
            ).all()

            # Combine sales and restocks into a single detailed list
            combined_report = [
                { "type:": "sale",
                  "id": sale.id,
                  "timestamp": sale.timestamp,
                  "total_amt": sale.total_amt,
                  "balance": sale.balance }
                for sale in sales
            ] + [
                { "type:": "refill",
                  "id": restock.id,
                  "timestamp": restock.timestamp,
                  "total_amt": restock.total_amt,
                  "balance": restock.balance }
                for restock in restocks
            ]

            # Sort the combined report by timestamp in descending order
            combined_report.sort(key=lambda x: x["timestamp"], reverse=True)

            return combined_report
        else:
            # Fetch the total balance at the end of the date range
            balance = db.query(Transactions).filter(
                Transactions.timestamp <= end_date
            ).order_by(Transactions.timestamp.desc()).first()

            return balance.balance if balance else 0
    except Exception as e:
        print(f"Error generating balance report in query: {e}")
        return [] if is_verbose else 0

# Baristas:
    # Sell drinks     

##################################################
# Baristas sell drinks by creating a new order in the database.
#
# Parameters:
#   - barista_ssn: The SSN of the barista who prepared the order.
#   - payment_method: The payment method used for the order (e.g., "Cash", "Card").
#   - order_items: A list of dictionaries, where each dictionary contains:
#      - menu_item: The name of the menu item ordered.
#      - item_quant: The quantity of the menu item ordered.
#
# Returns:
#   - The order ID if successful.
#   - None if there was an error.
##################################################
def sell_drinks(barista_ssn, payment_method, order_items):
    """
    Baristas sell drinks by creating a new order in the database.

    Parameters:
    - barista_ssn: The SSN of the barista who prepared the order.
    - payment_method: The payment method used for the order (e.g., "Cash", "Card").
    - order_items: A list of dictionaries, where each dictionary contains:
        - menu_item: The name of the menu item ordered.
        - item_quant: The quantity of the menu item ordered.

    Returns:
    - The order ID if successful.
    - None if there was an error.
    """
    # Validate barista_ssn format
    if not isinstance(barista_ssn, str) or not re.match(r'^\d{3}-\d{2}-\d{4}$', barista_ssn):
        raise ValueError("Invalid barista SSN format. Expected format: XXX-XX-XXXX.")

    # Validate payment_method
    if payment_method not in ["Cash", "Card"]:
        raise ValueError("Invalid payment method. Must be 'Cash' or 'Card'.")

    # Validate order_items
    if not isinstance(order_items, list) or not all(
        isinstance(item, dict) and "menu_item" in item and "item_quant" in item for item in order_items
    ):
        raise ValueError("Invalid order_items format. Must be a list of dictionaries with 'menu_item' and 'item_quant'.")

    try:
        db = next(get_db())

        # Create a new order
        new_order = Order(
            timestamp=func.now(),
            total_amt=0.01,  # Initialize with a small value, will be updated later
            payment_method=payment_method,
            prepared_by=barista_ssn
        )
        db.add(new_order)
        db.commit()  # Commit to generate the order ID
        order_id = new_order.id

        # Create customer orders and calculate total amount
        total_amt = 0
        for item in order_items:
            menu_item = db.query(MenuItem).filter(MenuItem.name == item["menu_item"]).first()
            if not menu_item:
                raise ValueError(f"Menu item '{item['menu_item']}' does not exist.")

            # Add customer order
            customer_order = Transactions(
                order_id=order_id,
                menu_item=item["menu_item"],
                item_quant=item["item_quant"]
            )
            db.add(customer_order)

            # Calculate total amount
            total_amt += menu_item.price * item["item_quant"]

            # Reduce inventory based on the recipe
            recipe_ingredients = db.query(RecipeIngredients).filter(
                RecipeIngredients.menu_item == item["menu_item"]
            ).all()
            for ingredient in recipe_ingredients:
                inventory_item = db.query(Inventory).filter(Inventory.name == ingredient.inventory_name).first()
                if not inventory_item:
                    raise ValueError(f"Inventory item '{ingredient.inventory_name}' does not exist.")
                if inventory_item.stock_quantity < ingredient.quantity * item["item_quant"]:
                    raise ValueError(f"Not enough stock for inventory item '{ingredient.inventory_name}'.")
                inventory_item.stock_quantity -= ingredient.quantity * item["item_quant"]

        # Update the total amount in the order
        new_order.total_amt = total_amt

        # Update the balance in the transactions table
        balance = db.query(Transactions).filter(Transactions.type == "balance").first()
        if not balance:
            raise ValueError("Balance record does not exist.")
        balance.balance += total_amt

        # Commit all changes
        db.commit()
        return order_id
    except Exception as e:
        print(f"Error processing order in query: {e}")
        return None

# fetch baristas
# reduce inventory for each order
# fetch manager
# fetch customer orders
# create new customer order

# create all queries required by the application 