"""
Agent Tools for SmartHR Assistant
These tools enable the AI to perform actions beyond just answering questions.
"""
from langchain.tools import tool
from datetime import datetime, timedelta
from typing import Optional
import sqlite3
import os
from backend.vector_store_local import get_vector_store

@tool
def calculate_leave_days(start_date: str, end_date: str) -> str:
    """
    Calculate the number of working days between two dates (excludes weekends).
    
    Args:
        start_date: Start date in YYYY-MM-DD format (e.g., "2024-12-20")
        end_date: End date in YYYY-MM-DD format (e.g., "2025-01-05")
    
    Returns:
        String describing the number of working days
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        if start > end:
            return "Error: Start date must be before end date."
        
        # Count working days (Monday=0, Sunday=6)
        working_days = 0
        current = start
        
        while current <= end:
            if current.weekday() < 5:  # Monday to Friday
                working_days += 1
            current += timedelta(days=1)
            
        total_days = (end - start).days + 1
        weekend_days = total_days - working_days
        
        return f"Between {start_date} and {end_date}: {working_days} working days ({total_days} total days, {weekend_days} weekend days)"
        
    except Exception as e:
        return f"Error calculating days: {str(e)}. Please use YYYY-MM-DD format."

@tool
def check_leave_balance(employee_id: str) -> str:
    """
    Check the leave balance for a specific employee.
    
    Args:
        employee_id: The employee's username/ID (e.g., "admin", "employee")
    
    Returns:
        String describing the employee's leave balance
    """
    # Connect to the chat history DB (we'll reuse it for employee data)
    db_path = os.path.join(os.getcwd(), "data", "chat_history.db")
    
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # Check if leave_balances table exists, create if not
        c.execute('''CREATE TABLE IF NOT EXISTS leave_balances
                     (employee_id TEXT PRIMARY KEY, 
                      annual_leave INTEGER DEFAULT 20,
                      sick_leave INTEGER DEFAULT 10,
                      last_updated TIMESTAMP)''')
        
        # Check if employee exists, if not, create default
        c.execute("SELECT annual_leave, sick_leave FROM leave_balances WHERE employee_id=?", (employee_id,))
        result = c.fetchone()
        
        if not result:
            # Initialize default leave balance
            c.execute("INSERT INTO leave_balances VALUES (?, 20, 10, datetime('now'))", (employee_id,))
            conn.commit()
            result = (20, 10)
        
        conn.close()
        
        annual, sick = result
        return f"Leave Balance for {employee_id}:\n- Annual Leave: {annual} days\n- Sick Leave: {sick} days"
        
    except Exception as e:
        return f"Error checking leave balance: {str(e)}"

@tool
def search_policy(query: str) -> str:
    """
    Search for specific HR policies using semantic search.
    Use this when the user asks about a specific policy topic.
    
    Args:
        query: The policy topic to search for (e.g., "maternity leave", "remote work policy")
    
    Returns:
        Relevant policy information from the knowledge base
    """
    try:
        vector_store = get_vector_store()
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        docs = retriever.invoke(query)
        
        if not docs:
            return "No relevant policy found. Please contact HR directly."
        
        result = f"Found {len(docs)} relevant policy sections:\n\n"
        for i, doc in enumerate(docs):
            source = os.path.basename(doc.metadata.get('source', 'Unknown'))
            page = doc.metadata.get('page', 'N/A')
            result += f"[{i+1}] {source} (Page {page}):\n{doc.page_content[:300]}...\n\n"
        
        return result
        
    except Exception as e:
        return f"Error searching policies: {str(e)}"

@tool
def draft_leave_request(employee_id: str, start_date: str, end_date: str, leave_type: str, reason: str) -> str:
    """
    Draft a formal leave request email for the employee.
    
    Args:
        employee_id: Employee's ID
        start_date: Leave start date (YYYY-MM-DD)
        end_date: Leave end date (YYYY-MM-DD)
        leave_type: Type of leave (e.g., "Annual", "Sick", "Maternity")
        reason: Brief reason for leave
    
    Returns:
        A formatted email draft
    """
    try:
        # Calculate days inline
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        working_days = 0
        current = start
        while current <= end:
            if current.weekday() < 5:
                working_days += 1
            current += timedelta(days=1)
        
        email = f"""Subject: Leave Request - {leave_type} Leave

Dear HR Team,

I am writing to formally request {leave_type} leave from {start_date} to {end_date}.

Duration: {working_days} working days

Reason: {reason}

I have ensured that all my current tasks will be completed or delegated appropriately before my leave begins. I will be available via email for any urgent matters.

Please let me know if you require any additional information.

Best regards,
{employee_id}
"""
        return email
        
    except Exception as e:
        return f"Error drafting leave request: {str(e)}"

@tool
def apply_leave(employee_id: str, start_date: str, end_date: str, leave_type: str, reason: str) -> str:
    """
    Apply for leave and update the employee's leave balance.
    This tool will validate the balance, deduct days, and record the leave.
    
    Args:
        employee_id: Employee's ID
        start_date: Leave start date (YYYY-MM-DD)
        end_date: Leave end date (YYYY-MM-DD)
        leave_type: Type of leave ("Annual" or "Sick")
        reason: Brief reason for leave
    
    Returns:
        Confirmation message with updated balance
    """
    try:
        # 1. Calculate working days
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        if start > end:
            return "Error: Start date must be before end date."
        
        working_days = 0
        current = start
        while current <= end:
            if current.weekday() < 5:
                working_days += 1
            current += timedelta(days=1)
        
        # 2. Connect to database
        db_path = os.path.join(os.getcwd(), "data", "chat_history.db")
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # 3. Create tables if they don't exist
        c.execute('''CREATE TABLE IF NOT EXISTS leave_balances
                     (employee_id TEXT PRIMARY KEY, 
                      annual_leave INTEGER DEFAULT 20,
                      sick_leave INTEGER DEFAULT 10,
                      last_updated TIMESTAMP)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS leave_applications
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      employee_id TEXT,
                      start_date TEXT,
                      end_date TEXT,
                      leave_type TEXT,
                      reason TEXT,
                      days_used INTEGER,
                      status TEXT,
                      applied_date TIMESTAMP)''')
        
        # 4. Get current balance
        c.execute("SELECT annual_leave, sick_leave FROM leave_balances WHERE employee_id=?", (employee_id,))
        result = c.fetchone()
        
        if not result:
            # Initialize default if employee doesn't exist
            c.execute("INSERT INTO leave_balances VALUES (?, 20, 10, datetime('now'))", (employee_id,))
            conn.commit()
            annual_balance, sick_balance = 20, 10
        else:
            annual_balance, sick_balance = result
        
        # 5. Validate balance
        if leave_type.lower() == "annual":
            if annual_balance < working_days:
                conn.close()
                return f"❌ Insufficient balance. You have {annual_balance} annual leave days, but need {working_days} days."
            
            # Deduct from annual
            new_annual = annual_balance - working_days
            c.execute("UPDATE leave_balances SET annual_leave=?, last_updated=datetime('now') WHERE employee_id=?",
                     (new_annual, employee_id))
            remaining_balance = new_annual
            balance_type = "Annual Leave"
            
        elif leave_type.lower() == "sick":
            if sick_balance < working_days:
                conn.close()
                return f"❌ Insufficient balance. You have {sick_balance} sick leave days, but need {working_days} days."
            
            # Deduct from sick
            new_sick = sick_balance - working_days
            c.execute("UPDATE leave_balances SET sick_leave=?, last_updated=datetime('now') WHERE employee_id=?",
                     (new_sick, employee_id))
            remaining_balance = new_sick
            balance_type = "Sick Leave"
        else:
            conn.close()
            return f"❌ Invalid leave type. Please use 'Annual' or 'Sick'."
        
        # 6. Record the leave application
        c.execute("""INSERT INTO leave_applications 
                     (employee_id, start_date, end_date, leave_type, reason, days_used, status, applied_date)
                     VALUES (?, ?, ?, ?, ?, ?, 'Approved', datetime('now'))""",
                 (employee_id, start_date, end_date, leave_type, reason, working_days))
        
        conn.commit()
        conn.close()
        
        # 7. Return confirmation
        return f"""✅ Leave Application Approved!

Leave Details:
- Period: {start_date} to {end_date}
- Duration: {working_days} working days
- Type: {leave_type} Leave
- Reason: {reason}

Updated Balance:
- {balance_type}: {remaining_balance} days remaining

Your leave has been recorded in the system."""
        
    except Exception as e:
        return f"Error applying for leave: {str(e)}"

# Export all tools as a list for the agent
ALL_TOOLS = [
    calculate_leave_days,
    check_leave_balance,
    search_policy,
    draft_leave_request,
    apply_leave  # New tool!
]
