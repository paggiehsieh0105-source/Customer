import streamlit as pd
import streamlit as st
import sqlite3
from datetime import datetime

# 設定網頁標題與佈局
st.set_page_config(page_title="代工客戶進度與異常追蹤系統", layout="wide")
st.title("🏭 代工客戶進度與異常追蹤系統")

DB_FILE = 'oem_tracker.db'

# 資料庫連線輔助函式
def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

# --- 頁籤規劃 ---
tab1, tab2, tab3 = st.tabs(["📊 總覽與進度更新", "⚠️ 異常反饋與追蹤", "➕ 新增客戶與批次"])

# ==========================================
# 頁籤 1：總覽與進度更新
# ==========================================
with tab1:
    st.header("當前生產批次總覽")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    # 讀取所有批次與客戶名稱
    cursor.execute('''
        SELECT b.batch_id, c.company_name, b.item_name, b.target_qty, b.prod_status, b.current_progress, b.deposit_status, b.balance_status
        FROM production_batches b
        JOIN customers c ON b.customer_id = c.customer_id
    ''')
    batches = cursor.fetchall()
    conn.close()
    
    if not batches:
        st.info("目前無生產批次資料，請至第三頁籤新增。")
    else:
        # 下拉選單：選擇要更新的批次
        batch_options = [f"{b[0]} | {b[1]} | {b[2]}" for b in batches]
        selected_option = st.selectbox("請選擇要查看或修改的生產批次：", batch_options)
        selected_batch_id = selected_option.split(" | ")[0]
        
        # 找出該筆選定的詳細資料
        current_batch = next(b for b in batches if b[0] == selected_batch_id)
        
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("⚙️ 進度更新")
            # 生態狀態選單
            status_list = ['排產中', '原料到位', '大貨生產中', '品檢中', '已出貨']
            current_status_idx = status_list.index(current_batch[4]) if current_batch[4] in status_list else 0
            new_status = st.selectbox("生產當前狀態", status_list, index=current_status_idx)
            
            # 進度說明文字
            new_progress = st.text_area("進度補充說明", value=current_batch[5])
            
        with col2:
            st.subheader("💰 款項狀態更新")
            pay_status_list = ['未請款', '已開發票', '已收訖（可開工）', '已收訖（可出貨/結案）']
            
            dep_idx = pay_status_list.index(current_batch[6]) if current_batch[6] in pay_status_list else 0
            bal_idx = pay_status_list.index(current_batch[7]) if current_batch[7] in pay_status_list else 0
            
            new_dep_status = st.selectbox("訂金收支狀態", pay_status_list, index=dep_idx)
            new_bal_status = st.selectbox("尾款收支狀態", pay_status_list, index=bal_idx)
            
        # 儲存進度更新
        if st.button("💾 儲存進度與款項更新", type="primary"):
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE production_batches 
                SET prod_status = ?, current_progress = ?, deposit_status = ?, balance_status = ?
                WHERE batch_id = ?
            ''', (new_status, new_progress, new_dep_status, new_bal_status, selected_batch_id))
            conn.commit()
            conn.close()
            st.success(f"🎉 批次 {selected_batch_id} 更新成功！")
            st.rerun()

# ==========================================
# 頁籤 2：異常反饋與追蹤
# ==========================================
with tab2:
    st.header("異常問題與修正紀錄")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT batch_id, item_name FROM production_batches")
    all_batches = cursor.fetchall()
    conn.close()
    
    if not all_batches:
        st.info("暫無批次，無法填寫異常反饋。")
    else:
        batch_options_t2 = [f"{b[0]} ({b[1]})" for b in all_batches]
        selected_option_t2 = st.selectbox("選擇要管理異常的批次：", batch_options_t2, key="t2_select")
        target_batch_id = selected_option_t2.split(" (")[0]
        
        # 顯示該批次的歷史異常
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT issue_id, issue_source, issue_desc, action_plan, issue_status, updated_at FROM issue_logs WHERE batch_id = ?", (target_batch_id,))
        issues = cursor.fetchall()
        conn.close()
        
        st.subheader("📋 歷史反饋清單")
        if not issues:
            st.success("👍 該批次目前無任何異常紀錄，表現優良！")
        else:
            for is_id, is_src, is_desc, is_plan, is_status, is_time in issues:
                with st.expander(f"【{is_status}】來源: {is_src} (更新於: {is_time})"):
                    st.write(f"**問題描述：** {is_desc}")
                    st.write(f"**修正與改善措施：** {is_plan if is_plan else '尚未填寫'}")
                    
                    # 可以在摺疊面板裡直接更新處理狀態
                    new_is_status = st.selectbox("更新此問題狀態", ['待處理', '處理中', '已修正並驗證', '結案'], index=['待處理', '處理中', '已修正並驗證', '結案'].index(is_status), key=f"status_{is_id}")
                    new_is_plan = st.text_input("更新改善措施", value=is_plan if is_plan else "", key=f"plan_{is_id}")
                    
                    if st.button("更新此異常", key=f"btn_{is_id}"):
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        cursor.execute('''
                            UPDATE issue_logs 
                            SET issue_status = ?, action_plan = ?, updated_at = ?
                            WHERE issue_id = ?
                        ''', (new_is_status, new_is_plan, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), is_id))
                        conn.commit()
                        conn.close()
                        st.success("異常紀錄已更新！")
                        st.rerun()

        st.markdown("---")
        st.subheader("➕ 填報新異常/新反饋")
        with st.form("new_issue_form"):
            issue_source = st.selectbox("問題來源", ['內部品檢發現', '客戶打樣反饋', '出貨後客訴'])
            issue_desc = st.text_area("問題具體描述（請詳細填寫以便後續對照修正）")
            action_plan = st.text_area("初步修正與改善措施")
            issue_status = st.selectbox("初始處理狀態", ['待處理', '處理中'])
            
            if st.form_submit_button("🚨 送出異常反饋"):
                if not issue_desc:
                    st.error("請填寫問題具體描述！")
                else:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO issue_logs (batch_id, issue_source, issue_desc, action_plan, issue_status, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (target_batch_id, issue_source, issue_desc, action_plan, issue_status, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                    conn.commit()
                    conn.close()
                    st.success("新異常已成功登錄，請督促相關人員及時修正！")
                    st.rerun()

# ==========================================
# 頁籤 3:: 新增客戶與批次
# ==========================================
with tab3:
    st.header("新增基本資料")
    col_c1, col_c2 = st.columns(2)
    
    with col_c1:
        st.subheader("🏢 新增客戶資料")
        with st.form("new_customer_form"):
            c_id = st.text_input("客戶統編 (8碼)")
            c_name = st.text_input("公司名稱")
            c_contact = st.text_input("聯絡人姓名")
            c_phone = st.text_input("聯絡電話")
            c_addr = st.text_input("通訊地址")
            
            if st.form_submit_button("新增客戶"):
                if not c_id or not c_name:
                    st.error("統編與公司名稱為必填！")
                else:
                    conn = get_db_connection()
                    cursor = conn.connect().cursor() if hasattr(conn, 'connect') else conn.cursor()
                    try:
                        cursor.execute("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", (c_id, c_name, c_contact, c_phone, c_addr))
                        conn.commit()
                        st.success(f"客戶「{c_name}」新增成功！")
                    except sqlite3.IntegrityError:
                        st.error("該客戶統編已存在！")
                    finally:
                        conn.close()

    with col_c2:
        st.subheader("📦 新增生產批次")
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT customer_id, company_name FROM customers")
        cust_list = cursor.fetchall()
        conn.close()
        
        if not cust_list:
            st.warning("請先在左側建立客戶，才能建立生產批次。")
        else:
            with st.form("new_batch_form"):
                cust_options = [f"{c[0]} | {c[1]}" for c in cust_list]
                selected_cust = st.selectbox("選擇客戶", cust_options)
                b_id = st.text_input("生產批次編號 (例如: BATCH-202606-003)")
                i_name = st.text_input("代工品項名稱")
                t_qty = st.number_input("生產數量", min_value=0, step=1)
                
                if st.form_submit_button("開立生產批次"):
                    if not b_id or not i_name:
                        st.error("批次編號與品項名稱為必填！")
                    else:
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        try:
                            cursor.execute('''
                                INSERT INTO production_batches (batch_id, customer_id, item_name, target_qty, order_date)
                                VALUES (?, ?, ?, ?, ?)
                            ''', (b_id, selected_cust.split(" | ")[0], i_name, t_qty, datetime.now().strftime('%Y-%m-%d')))
                            conn.commit()
                            st.success(f"批次「{b_id}」開單成功！已自動同步至總覽。")
                        except sqlite3.IntegrityError:
                            st.error("該批次編號已重複！")
                        finally:
                            conn.close()