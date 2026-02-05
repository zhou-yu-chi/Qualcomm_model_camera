import os
import shutil
import random
from pathlib import Path

# ================= 設定區域 =================
# 原始資料路徑 (請把所有圖片和txt都丟在同一個資料夾，或分開設定)
SOURCE_IMAGES_DIR = r"C:\Users\5-005-072\Desktop\camera.tf\original\images"  # 你的原始圖片資料夾
SOURCE_LABELS_DIR = r"C:\Users\5-005-072\Desktop\camera.tf\original\labels"  # 你的原始標註資料夾 (如果跟圖片在一起就填一樣的路徑)

# 輸出路徑 (會自動建立)
DEST_DIR = "./datasets/my_dataset"

# 切分比例 (Train, Val, Test) -> 總和必須為 1
# 因為你資料少，建議 90% 訓練，10% 驗證，Test 設 0
TRAIN_RATIO = 0.9
VAL_RATIO = 0.1
TEST_RATIO = 0.0
# ===========================================

def split_dataset():
    # 1. 建立目標資料夾結構
    for split in ['train', 'val', 'test']:
        os.makedirs(f"{DEST_DIR}/{split}/images", exist_ok=True)
        os.makedirs(f"{DEST_DIR}/{split}/labels", exist_ok=True)
    
    # 2. 搜尋所有圖片
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tif'}
    images = [f for f in os.listdir(SOURCE_IMAGES_DIR) if Path(f).suffix.lower() in image_extensions]
    
    # 過濾掉沒有對應 txt 的圖片 (資料清洗)
    valid_images = []
    for img_name in images:
        label_name = Path(img_name).stem + '.txt'
        label_path = os.path.join(SOURCE_LABELS_DIR, label_name)
        if os.path.exists(label_path):
            valid_images.append(img_name)
        else:
            print(f"警告：找不到圖片 {img_name} 的標註檔，已跳過。")

    # 3. 隨機打亂並切分
    random.seed(42) # 固定種子，確保每次切分結果一樣
    random.shuffle(valid_images)
    
    total_count = len(valid_images)
    train_count = int(total_count * TRAIN_RATIO)
    val_count = int(total_count * VAL_RATIO)
    
    train_files = valid_images[:train_count]
    val_files = valid_images[train_count:train_count+val_count]
    test_files = valid_images[train_count+val_count:]

    print(f"總共有 {total_count} 張有效圖片。")
    print(f"分配：訓練集 {len(train_files)} 張, 驗證集 {len(val_files)} 張, 測試集 {len(test_files)} 張。")

    # 4. 執行複製
    def copy_files(files, split_name):
        for img_file in files:
            # 複製圖片
            src_img = os.path.join(SOURCE_IMAGES_DIR, img_file)
            dst_img = os.path.join(DEST_DIR, split_name, 'images', img_file)
            shutil.copy2(src_img, dst_img)
            
            # 複製標註
            label_file = Path(img_file).stem + '.txt'
            src_label = os.path.join(SOURCE_LABELS_DIR, label_file)
            dst_label = os.path.join(DEST_DIR, split_name, 'labels', label_file)
            shutil.copy2(src_label, dst_label)

    print("開始複製檔案...")
    copy_files(train_files, 'train')
    copy_files(val_files, 'val')
    copy_files(test_files, 'test')
    print(f"完成！資料集已建立於：{DEST_DIR}")

if __name__ == "__main__":
    split_dataset()