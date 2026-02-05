import os
import shutil
import subprocess
import glob

# ================= ⚙️ 設定區 =================

# 1. 你的原始模型 (.pt)
INPUT_MODEL_PATH = r"C:\Users\5-005-072\Desktop\camera.tf\model\best.pt"

# 2. 轉檔完成後要存到哪裡
OUTPUT_DIR = r"C:\Users\5-005-072\Desktop\camera.tf\model"
OUTPUT_FILENAME = "yolov8_w8a8_final.tflite"

# 3. 裝置名稱
DEVICE_NAME = "Dragonwing RB3 Gen 2 Vision Kit"

# ============================================

def main():
    print(f"🚀 [1/3] 啟動轉檔程序...")
    
    # 確保輸出資料夾存在
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    # 1. 組合指令
    # 這就是你在 CMD 打的那一行，只是我們用 Python 來幫你打
    cmd = [
        "python", "-m", "qai_hub_models.models.yolov8_det.export",
        "--ckpt-name", INPUT_MODEL_PATH,
        "--split-output",
        "--quantize", "w8a8",
        "--target-runtime", "tflite",
        "--device", DEVICE_NAME
        # 這裡不加 --skip-downloading-dataset，讓它自動去下載圖片
    ]

    print("🔄 [2/3] 正在呼叫高通官方工具 (會自動下載圖片校正)...")
    print(f"   執行指令: {' '.join(cmd)}")
    print("-" * 50)

    try:
        # 使用 subprocess 執行指令，並即時顯示輸出
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 轉檔失敗！錯誤代碼: {e.returncode}")
        return
    except Exception as e:
        print(f"\n❌ 發生未預期的錯誤: {e}")
        return

    print("-" * 50)
    print("📦 [3/3] 轉檔完成，正在搜尋並搬運檔案...")

    # 2. 搜尋最新的 .tflite 檔案
    # 高通工具通常會把檔案存在當前目錄下的 build 資料夾或 qai_hub_models_export 資料夾
    # 我們搜尋常見的位置
    
    found_file = None
    
    # 策略 A: 搜尋當前目錄下的所有 .tflite (依時間排序)
    search_patterns = [
        "*.tflite",
        "qai_hub_models_export/*.tflite",
        "build/*.tflite",
        "**/*.tflite" # 遞迴搜尋
    ]
    
    candidates = []
    for pattern in search_patterns:
        candidates.extend(glob.glob(pattern, recursive=True))
    
    # 過濾掉我們自己的目標檔案 (避免自己覆蓋自己造成誤判)
    target_full_path = os.path.abspath(os.path.join(OUTPUT_DIR, OUTPUT_FILENAME))
    candidates = [f for f in candidates if os.path.abspath(f) != target_full_path]

    if candidates:
        # 找出修改時間最新的那個檔案
        newest_file = max(candidates, key=os.path.getmtime)
        found_file = newest_file
        print(f"   🔎 找到最新產生的檔案: {found_file}")
    else:
        print("❌ 錯誤：指令執行成功，但找不到產生的 .tflite 檔案。")
        print("   請檢查一下你的資料夾，看看它被存到哪裡去了。")
        return

    # 3. 搬運檔案
    final_path = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
    
    try:
        if os.path.exists(final_path):
            os.remove(final_path)
            
        shutil.move(found_file, final_path)
        
        print("\n" + "="*50)
        print(f"🎉 大功告成！")
        print(f"📂 模型已自動搬運至: {final_path}")
        print("👉 記得最後跑一次 get_k.py 來取得參數！")
        print("="*50)
        
    except Exception as e:
        print(f"❌ 搬運檔案失敗: {e}")

if __name__ == "__main__":
    main()