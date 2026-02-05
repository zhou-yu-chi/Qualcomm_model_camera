import socket
import sys
import time
import re  # <--- 1. 記得加這個！用來過濾文字

# 這裡 import 你的 detection.py
import detection 
import json

# ================= 設定區 =================
# 請改成你電腦 (Computer 1) 的 IP 位址！
SERVER_IP = '192.168.0.101'  
SERVER_PORT = 5000
# =========================================

TARGET_LABELS = ["Round", "Flat", "IHW"] 

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
is_connected = False

def connect_to_pc():
    """嘗試連線到電腦"""
    global is_connected
    print(f"正在連線到電腦 {SERVER_IP}:{SERVER_PORT} ...")
    try:
        sock.connect((SERVER_IP, SERVER_PORT))
        print("✅ Socket 連線成功！")
        is_connected = True
    except Exception as e:
        print(f"❌ 連線失敗: {e}")
        print("請確認電腦端的 pc_server.py 有沒有先執行，且防火牆已關閉。")
        sys.exit(1)



# 2. 設定冷卻時間 (秒)：同一種東西，幾秒內不要重複傳？
COOLDOWN_SECONDS = 2.0 

# 用來記錄上一次傳送時間的字典
last_sent_time = {} 

def send_data_callback(message):
    global is_connected
    
    # 1. 嘗試解析 AI 回傳的 "一大堆話" (假設是 JSON 格式)
    try:
        # 如果你的 message 本身就是單純字串 (如 "silkworm")，這行會報錯跳到 except
        # 如果是 JSON 字串 (如 '{"label": "silkworm", "conf": 0.9}'), 就能轉成字典
        data = json.loads(message)
        
        # 假設結構是標準的 GStreamer 輸出，通常會有 'label' 欄位
        # 如果結構不同，請根據實際 print 出來的樣子調整 key
        detected_label = data.get('label') 
        confidence = data.get('confidence', 0.0) # 預設為 0
        
    except json.JSONDecodeError:
        # 如果不是 JSON，就當作純文字處理 (Fallback)
        detected_label = message.strip()
        confidence = 1.0 # 純文字無法判斷信心度，假設為 1

    # 2. 第一層過濾：是不是我們關心的 Labels
    # 如果辨識到的東西，不在我們的清單裡，直接無視 (return)
    found_target = False
    for target in TARGET_LABELS:
        if target in detected_label:
            found_target = True
            detected_label = target # 統一 label 名稱
            break
            
    if not found_target:
        return # 這是雜訊，直接結束，不傳送

    # 3. 第二層過濾：判斷是不是「剛剛才傳過」？ (防刷屏)
    current_time = time.time()
    
    # 檢查這個 label 上次傳送是什麼時候
    if detected_label in last_sent_time:
        last_time = last_sent_time[detected_label]
        # 如果距離上次傳送還不到冷卻時間，就跳過
        if current_time - last_time < COOLDOWN_SECONDS:
            return 

    # === 通過所有考驗，準備傳送！ ===
    
    # 更新傳送時間
    last_sent_time[detected_label] = current_time
    
    if is_connected:
        try:
            # 你可以選擇只傳 label，或是重組一個乾淨的字串傳過去
            # 這裡示範傳送乾淨的格式： "Label名稱"
            clean_message = detected_label 
            
            # 或者你想傳多一點資訊給電腦顯示：
            # clean_message = f"{detected_label}|{confidence:.2f}"
            
            msg_bytes = (clean_message + "\n").encode('utf-8')
            sock.sendall(msg_bytes)
            print(f"🚀 [已過濾並傳送] {clean_message} (距離上次: {COOLDOWN_SECONDS}s)")
        except Exception as e:
            print(f"⚠️ 傳送失敗: {e}")
            is_connected = False

def main():
    connect_to_pc()

    if hasattr(detection, 'register_callback'):
        detection.register_callback(send_data_callback)
        print("🔗 已掛載 Socket 傳送功能")
    else:
        print("❌ 錯誤：detection.py 裡面找不到 register_callback 函式")
        sys.exit(1)

    print("🎥 啟動 GStreamer 影像辨識...")
    
    try:
        detection.main()
    except KeyboardInterrupt:
        print("程式結束")
    finally:
        sock.close()

if __name__ == "__main__":
    main()