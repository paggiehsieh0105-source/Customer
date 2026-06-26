import sqlite3
from datetime import datetime

def insert_seed_data():
    conn = sqlite3.connect('oem_tracker.db')
    cursor = conn.cursor()
    
    # 確保啟用外鍵限制
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    print("【系統提示】開始寫入測試資料...")
    
    # 1. 寫入假客戶資料 (建立兩間公司)
    customers_data = [
        ('12345678', '美之源化妝品生技有限公司', '陳經理', '0911-222-333', '台北市大安區信義路四段100號'),
        ('87654321', '植萃美學肌研所', '林小姐', '0922-333-444', '台中市西屯區台灣大道三段200號')
    ]
    
    for cust in customers_data:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO customers (customer_id, company_name, contact_name, contact_phone, address)
                VALUES (?, ?, ?, ?, ?)
            ''', cust)
        except sqlite3.Error as e:
            print(f"寫入客戶資料失敗: {e}")

    # 2. 寫入假生產批次資料 (客戶A的大貨與客戶B的打樣)
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    batches_data = [
        # 批次 1：美之源的玻尿酸保濕精華液大貨
        ('BATCH-202606-001', '12345678', '玻尿酸保濕精華液 50ml', 3000, '大貨生產中', 
         '目前內料已調配完畢，正在進行充填包裝。', current_date, '2026-07-15', 0, 450000, '已收訖（可開工）', '未請款'),
         
        # 批次 2：植萃美學的積雪草舒緩面膜打樣
        ('BATCH-202606-002', '87654321', '積雪草舒緩面膜 (打樣評估)', 50, '排產中', 
         '打樣費已確認入帳，預計下週安排實驗室打樣。', current_date, '2026-07-05', 5000, 0, '已收訖（可開工）', '未請款')
    ]
    
    for batch in batches_data:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO production_batches (
                    batch_id, customer_id, item_name, target_qty, prod_status, 
                    current_progress, order_date, est_delivery_date, sample_fee, bulk_total_fee, deposit_status, balance_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', batch)
        except sqlite3.Error as e:
            print(f"寫入生產批次失敗: {e}")

    # 3. 寫入假問題與反饋紀錄 (針對批次 1 寫入一筆內部品檢異常)
    # 這裡 issue_id 會自動遞增，所以不需要傳入
    updated_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    issue_data = (
        'BATCH-202606-001', 
        '內部品檢發現', 
        '抽檢發現有約 2% 的瓶蓋螺牙有溢料滑牙現象，導致鎖不緊。', 
        '已緊急聯繫瓶器供應商更換該批次耗材，現場抽調出不良品並重新充填，預計耽誤 2 天工期。', 
        '處理中', 
        updated_time
    )
    
    try:
        cursor.execute('''
            INSERT INTO issue_logs (batch_id, issue_source, issue_desc, action_plan, issue_status, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', issue_data)
    except sqlite3.Error as e:
        print(f"寫入問題紀錄失敗: {e}")

    conn.commit()
    conn.close()
    print("【系統提示】測試資料寫入成功！")

if __name__ == '__main__':
    insert_seed_data()