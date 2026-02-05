import argparse
import tensorflow.lite as tflite
import os
import sys

def generate_k_param(model_path):
    if not os.path.exists(model_path):
        print(f"❌ 錯誤：找不到檔案 {model_path}")
        return

    print(f"📂 正在分析模型: {model_path}")

    # 載入模型
    try:
        interpreter = tflite.Interpreter(model_path=model_path)
        interpreter.allocate_tensors()
        output_details = interpreter.get_output_details()
    except Exception as e:
        print(f"❌ 無法讀取模型，請確認檔案是否損毀或格式錯誤。\n錯誤訊息: {e}")
        return

    # 準備容器
    layers = {
        "boxes": None,   # 存 (scale, offset)
        "scores": None,
        "classes": None
    }

    print("\n🔍 模型輸出層詳細資料：")
    print("-" * 80)
    print(f"{'Name':<30} | {'Shape':<15} | {'Scale':<10} | {'Offset':<10}")
    print("-" * 80)

    # 第一輪：掃描並印出資訊
    candidates = []
    for i, out in enumerate(output_details):
        name = out['name'].lower()
        shape = out['shape']
        scale, zero_point = out['quantization']
        
        print(f"{out['name']:<30} | {str(shape):<15} | {scale:<10.6f} | {zero_point:<10}")
        candidates.append((name, shape, scale, zero_point))

    print("-" * 80)

    # 第二輪：智慧配對 (使用關鍵字 + 形狀 + 數值檢查)
    for name, shape, scale, zp in candidates:
        # 1. 找 Boxes (通常最後一維是 4)
        if shape[-1] == 4 or "box" in name:
            layers["boxes"] = (scale, zp)
            continue

        # 2. 找 Scores (關鍵字 score, conf 或形狀對應)
        # 關鍵修正：如果遇到形狀一樣的，我們要選 Scale 不為 0 的那個當分數！
        if "score" in name or "conf" in name:
            layers["scores"] = (scale, zp)
        
        # 3. 找 Classes (關鍵字 class, category)
        elif "class" in name:
            layers["classes"] = (scale, zp)

    # 第三輪：如果關鍵字沒抓到，用形狀補救 (Fallback)
    if layers["scores"] is None:
        for name, shape, scale, zp in candidates:
            if len(shape) == 2 and scale > 0 and layers["boxes"] != (scale, zp):
                print(f"⚠️ 自動判定 {name} 為 Scores 層 (因為 Scale > 0)")
                layers["scores"] = (scale, zp)
                break

    # ================= 產生字串 =================
    # 格式順序：Offsets, Scales
    # GStreamer 順序通常是: Boxes, Scores, Classes
    
    final_offsets = []
    final_scales = []
    
    # 1. Boxes
    if layers["boxes"]:
        final_scales.append(f"{layers['boxes'][0]}")
        final_offsets.append(f"{float(layers['boxes'][1])}")
    else:
        print("❌ 嚴重警告：找不到 Boxes 層！")
        final_scales.append("1.0")
        final_offsets.append("0.0")

    # 2. Scores
    if layers["scores"]:
        final_scales.append(f"{layers['scores'][0]}")
        final_offsets.append(f"{float(layers['scores'][1])}")
    else:
        print("❌ 嚴重警告：找不到 Scores 層！")
        final_scales.append("1.0")
        final_offsets.append("0.0")

    # 3. Classes (包含自動修正邏輯)
    if layers["classes"]:
        c_scale = layers["classes"][0]
        c_offset = float(layers["classes"][1])
        
        # 🔥🔥🔥 關鍵修正：如果 Classes Scale 為 0.0，強制改成 1.0 🔥🔥🔥
        if c_scale == 0.0:
            print("🔧 [自動修正] 偵測到 Classes Scale 為 0.0，已強制修正為 1.0 (避免 GStreamer 輸出為 0)")
            c_scale = 1.0
            
        final_scales.append(f"{c_scale}")
        final_offsets.append(f"{c_offset}")
    else:
        # 如果模型裡真的沒有 classes 層，我們補上預設值
        final_scales.append("1.0")
        final_offsets.append("0.0")

    k_string = f'"YOLOv8,q-offsets=<{", ".join(final_offsets)}>,q-scales=<{", ".join(final_scales)}>"'

    print("\n✅ 參數生成完畢！請直接複製下面這一行：")
    print("=" * 80)
    print(f'-k {k_string}')
    print("=" * 80)

if __name__ == "__main__":
    # 如果有給參數就用參數，沒給就問使用者
    if len(sys.argv) > 1:
        model_path = sys.argv[1]
    else:
        # 預設路徑 (你可以自己改這裡)
        default_path = r"C:\Users\5-005-072\Desktop\camera.tf\model\yolov8_w8a8_final.tflite"
        
        if os.path.exists(default_path):
             model_path = default_path
        else:
             model_path = input("請輸入 .tflite 模型檔案的完整路徑: ").strip().replace('"', '')

    generate_k_param(model_path)