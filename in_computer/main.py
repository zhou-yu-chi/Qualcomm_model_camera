import socket

# 設定你的電腦 IP (如果不知道，可以設為 '0.0.0.0' 代表接受所有連線)
HOST = '0.0.0.0'  
PORT = 5000        # 設定一個 Port，要跟相機端一樣

def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # 避免重開程式時發生 "Address already in use" 錯誤
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"💻 電腦伺服器啟動！正在監聽 Port {PORT}...")
        print("等待相機連線中...")

        # 等待連線 (程式會停在這裡直到相機連上)
        conn, addr = server_socket.accept()
        with conn:
            print(f"✅ 連線成功！來自: {addr}")
            
            while True:
                # 建議將接收緩衝區加大到 4096，以免資料太長被切斷
                data = conn.recv(4096) 
                if not data:
                    print("相機斷開連線")
                    break
                
                # 解碼
                msg = data.decode('utf-8', errors='ignore') # 加入 errors='ignore' 避免解碼錯誤

                print(msg)
                
                # 如果沒有 "silkworm"，程式會直接跑下一圈，什麼都不顯示
                
    except Exception as e:
        print(f"❌ 發生錯誤: {e}")
    finally:
        server_socket.close()

if __name__ == "__main__":
    start_server()