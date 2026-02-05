from ultralytics import YOLO

# Windows 系統必須加這一行，否則會報錯
if __name__ == '__main__':
    
    # 1. 載入模型
    model = YOLO('yolov8n.pt') 

    # 2. 開始訓練
    # 建議加入 workers=2 避免 Windows 記憶體溢出或報錯
    results = model.train(
        data=r'C:\Users\5-005-072\Desktop\camera.tf\original\data.yaml',
        epochs=100, 
        imgsz=640, 
        device=0,
        workers=2,   # Windows 建議設定，避免預設值過高導致報錯
        batch=16,    # 顯卡記憶體如果不夠(OOM)，可以把這個改小 (例如 8 或 4)
        
        # --- 資料增強參數 (你的設定很棒，維持原樣) ---
        degrees=15.0,
        translate=0.1,
        scale=0.5,
        fliplr=0.5,
        flipud=0.0,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
    )

    # 3. 驗證模型
    metrics = model.val()
    
    # 4. 訓練結束提示
    # 你的 .pt 檔已經自動存好了，不需要 export
    print("訓練完成！")
    print(f"最佳模型路徑請查看: {results.save_dir}\\weights\\best.pt")