import sqlite3
from datetime import datetime

def initialize_database():
    # 連結到 SQLite 資料庫（若檔案不存在會自動建立）
    conn = sqlite3.connect('oem_tracker.db')
    cursor = conn.cursor()
    
    # 強制啟用 SQLite 的外鍵約束功能
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # 1. 建立客戶主檔表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            company_name TEXT NOT NULL,
            contact_name TEXT,
            contact_phone TEXT,
            address TEXT
        )
    ''')
    
    # 2. 建立生產與款項追蹤表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS production_batches (
            batch_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            item_name TEXT NOT NULL,
            target_qty INTEGER DEFAULT 0,
            prod_status TEXT DEFAULT '排產中',
            current_progress TEXT,
            order_date TEXT,
            est_delivery_date TEXT,
            sample_fee INTEGER DEFAULT 0,
            bulk_total_fee INTEGER DEFAULT 0,
            deposit_status TEXT DEFAULT '未請款',
            balance_status TEXT DEFAULT '未請款',
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
                ON UPDATE CASCADE ON DELETE RESTRICT
        )
    ''')
    
    # 3. 建立問題反饋與修正紀錄表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS issue_logs (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id TEXT NOT NULL,
            issue_source TEXT,
            issue_desc TEXT NOT NULL,
            action_plan TEXT,
            issue_status TEXT DEFAULT '待處理',
            updated_at TEXT,
            FOREIGN KEY (batch_id) REFERENCES production_batches(batch_id)
                ON UPDATE CASCADE ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()
    print("【系統提示】SQLite 資料庫與核心資料表已成功建立/驗證！")

if __name__ == '__main__':
    initialize_database()