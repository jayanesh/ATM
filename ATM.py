import mysql.connector as ms

# Database connection setup and creation
def connect_to_db():
    try:
        db = ms.connect(
            host="localhost",
            user="root",
            password="root"
        )
        cursor = db.cursor()

        # Create the database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS atm_system")
        cursor.execute("USE atm_system")

        # Create 'accounts' table if it doesn't exist
        create_accounts_table = """
        CREATE TABLE IF NOT EXISTS accounts (
            account_id INT AUTO_INCREMENT PRIMARY KEY,
            account_number VARCHAR(20) UNIQUE NOT NULL,
            account_holder_name VARCHAR(100),
            pin_code CHAR(4) NOT NULL,
            balance DECIMAL(10, 2) DEFAULT 0.00,
            account_status ENUM('Active', 'Blocked') DEFAULT 'Active'
        );
        """
        cursor.execute(create_accounts_table)

        # Create 'transactions' table if it doesn't exist
        create_transactions_table = """
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id INT AUTO_INCREMENT PRIMARY KEY,
            account_id INT,
            transaction_type ENUM('Deposit', 'Withdraw') NOT NULL,
            amount DECIMAL(10, 2) NOT NULL,
            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts(account_id)
        );
        """
        cursor.execute(create_transactions_table)
        db.commit()
        print("Database and tables set up successfully.")
        return db
    except Exception as e:
        print("An error occurred while setting up the database:", e)
        return None

# ATM Functions
# Authenticate the user
def authenticate_user(cursor, account_number, pin_code):
    query = "SELECT account_id FROM accounts WHERE account_number = %s AND pin_code = %s AND account_status = 'Active'"
    cursor.execute(query, (account_number, pin_code))
    account = cursor.fetchone()
    if account:
        print("Login successful.")
        return account[0]  # account_id
    else:
        print("Invalid account number or PIN.")
        return None

# Check account balance
def check_balance(cursor, account_id):
    query = "SELECT balance FROM accounts WHERE account_id = %s"
    cursor.execute(query, (account_id,))
    balance = cursor.fetchone()[0]
    print(f"Your current balance is: {balance}")
    return balance

# Deposit amount
def deposit(cursor, db, account_id, amount):
    update_query = "UPDATE accounts SET balance = balance + %s WHERE account_id = %s"
    cursor.execute(update_query, (amount, account_id))
    db.commit()
    # Log the transaction
    trans_query = "INSERT INTO transactions (account_id, transaction_type, amount) VALUES (%s, 'Deposit', %s)"
    cursor.execute(trans_query, (account_id, amount))
    db.commit()
    print(f"Deposited {amount}. Balance updated.")

# Withdraw amount
def withdraw(cursor, db, account_id, amount):
    balance = check_balance(cursor, account_id)
    if balance >= amount:
        update_query = "UPDATE accounts SET balance = balance - %s WHERE account_id = %s"
        cursor.execute(update_query, (amount, account_id))
        db.commit()
        # Log the transaction
        trans_query = "INSERT INTO transactions (account_id, transaction_type, amount) VALUES (%s, 'Withdraw', %s)"
        cursor.execute(trans_query, (account_id, amount))
        db.commit()
        print(f"Withdrew {amount}. Balance updated.")
    else:
        print("Insufficient funds.")

# Print mini statement
def mini_statement(cursor, account_id):
    query = """
    SELECT transaction_type, amount, transaction_date
    FROM transactions
    WHERE account_id = %s
    ORDER BY transaction_date DESC
    LIMIT 5
    """
    cursor.execute(query, (account_id,))
    transactions = cursor.fetchall()
    print("\n--- Mini Statement ---")
    for trans in transactions:
        print(f"{trans[2]} | {trans[0]} | Amount: {trans[1]}")
    print("----------------------")

# Main program logic
def main():
    db = connect_to_db()
    if db is None:
        return
    cursor = db.cursor()
    account_number = input("Enter account number: ")
    pin_code = input("Enter PIN: ")
    account_id = authenticate_user(cursor, account_number, pin_code)
    if account_id:
        while True:
            print("\n1. Check Balance")
            print("2. Deposit")
            print("3. Withdraw")
            print("4. Mini Statement")
            print("5. Exit")
            choice = input("Choose an option: ")
            if choice == '1':
                check_balance(cursor, account_id)
            elif choice == '2':
                amount = float(input("Enter amount to deposit: "))
                deposit(cursor, db, account_id, amount)
            elif choice == '3':
                amount = float(input("Enter amount to withdraw: "))
                withdraw(cursor, db, account_id, amount)
            elif choice == '4':
                mini_statement(cursor, account_id)
            elif choice == '5':
                print("Thank you for using the ATM system.")
                break
            else:
                print("Invalid choice. Please try again.")
    cursor.close()
    db.close()

# start of the program
main()
