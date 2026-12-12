import mysql.connector
from dotenv import load_dotenv
import os
load_dotenv()
password = os.getenv("password")
DB = {"host": "localhost","port": 3306,"user": "root","password": password }

DB_NAME = "support_tickets_db"

def init_db():
    ctx = get_connection()
    try:
        cur = ctx.cursor()
        cur.execute(f"USE {DB_NAME}")
        cur.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INT AUTO_INCREMENT PRIMARY KEY,
            customer_name VARCHAR(100) NOT NULL,
            title VARCHAR(150) NOT NULL,
            description TEXT NOT NULL,
            priority VARCHAR(10) NOT NULL,
            status VARCHAR(20) NOT NULL)
        ''')
        ctx.commit()
    finally:
        cur.close()
        ctx.close()

def get_connection():
    return mysql.connector.connect(**DB, database=DB_NAME)

def create_ticket(ticket:dict):
    ctx = get_connection()
    try:
        cur = ctx.cursor()
        cur.execute(
            """
            INSERT INTO tickets (customer_name, title, description, priority, status)
            VALUES (%s, %s, %s, %s, %s)""",
            (ticket["customer_name"], ticket["title"], ticket["description"], ticket["priority"], ticket["status"]))
        ctx.commit()

    except mysql.connector.Error:
        ctx.rollback()
        raise 
    finally:
        if cur:
            cur.close()
        ctx.close()

def get_tickets(priority,status):
    conn = get_connection()
    try:
        cur = conn.cursor()
        qwery = "SELECT * FROM tickets WHERE 1 = 1"
        val = []
        if priority:
            qwery += " AND priority = %s"
            val.append(priority)
        if status:
            qwery += " AND status = %s"
            val.append(status)
            print(qwery)
            print(val)
        cur.execute(qwery,tuple(val))
        return cur.fetchall()
    finally:
        if cur:
            cur.close()
        conn.close()

def get_ticket_by_id(id:int):
    ctx = get_connection()
    try:
        cur = ctx.cursor(dictionary=True)
        cur.execute("SELECT * FROM tickets WHERE id = %s",(id,))
        found = cur.fetchone()
        return found
    finally:
        if cur:
            cur.close()
        ctx.close()

def update_status(new_status,id,old_status):
    ctx = get_connection()
    try:
        cur = ctx.cursor()
        cur.execute("UPDATE tickets SET status = %s WHERE id = %s",(new_status,id))
        cur.execute('''
        INSERT INTO satatu_history (ticket_id,old_status,new_status)
        VALUES (%s,%s,%s)''',(id,old_status,new_status))
        ctx.commit()
    except mysql.connector.Error:
        ctx.rollback()
        raise
    finally:
        if cur:
            cur.close()
        ctx.close()

def get_summery():
    ctx = get_connection()
    try:
        cur = ctx.cursor()
        cur.execute("SELECT status , COUNT(*) AS total FROM tickets GROUP BY status")
        return cur.fetchall()
    finally:
        if cur:
            cur.close()
        ctx.close()

def delete_ticket(id):
    ctx = get_connection()
    try:
        cur = ctx.cursor()
        cur.execute("DELETE FROM tickets WHERE id = %s",(id,))
        ctx.commit()
    except mysql.connector.Error:
        ctx.rollback()
        raise
    finally:
        if cur:
            cur.close()
        ctx.close()

def init_status_history():
    ctx = get_connection()
    try:
        cur = ctx.cursor()
        cur.execute('''
        CREATE TABLE IF NOT EXISTS satatu_history (
        id INT AUTO_INCREMENT PRIMARY KEY,
        ticket_id INT,
        old_status VARCHAR(20),
        new_status VARCHAR(20))
        ''')
        ctx.commit()
    except mysql.connector.Error:
        ctx.rollback()
        raise
    finally:
        if cur:
            cur.close()
        ctx.close()

def get_history_by_id(id):
    ctx = get_connection()
    try:
        cur = ctx.cursor(dictionary=True)
        cur.execute("SELECT * FROM satatu_history WHERE ticket_id = %s ORDER BY id ASC",(id,))
        return cur.fetchall()
    finally:
        if cur:
            cur.close()
        ctx.close()
