# tools/build_onnx_bge_small.py
import os
from optimum.onnxruntime import ORTModelForFeatureExtraction
from transformers import AutoTokenizer
from onnxruntime.quantization import quantize_dynamic, QuantType

MODEL_ID = "BAAI/bge-small-en-v1.5"
FP32_DIR = "onnx-bge-small"
INT8_DIR = "onnx-bge-small-int8"

def main():
    os.makedirs(FP32_DIR, exist_ok=True)
    os.makedirs(INT8_DIR, exist_ok=True)

    # 1) Export FP32 ONNX (feature-extraction)
    print("Exporting FP32 ONNX...")
    # Download tokenizer so it's cached for the API
    AutoTokenizer.from_pretrained(MODEL_ID)
    ort_model = ORTModelForFeatureExtraction.from_pretrained(
        MODEL_ID,
        export=True,                 # <-- this triggers export from HF model
    )
    ort_model.save_pretrained(FP32_DIR)
    print(f"Saved FP32 to ./{FP32_DIR}/model.onnx")

    # 2) Quantize to INT8
    print("Quantizing to INT8...")
    src = os.path.join(FP32_DIR, "model.onnx")
    dst = os.path.join(INT8_DIR, "model.onnx")
    quantize_dynamic(src, dst, weight_type=QuantType.QInt8)
    print(f"Saved INT8 to ./{INT8_DIR}/model.onnx")

if __name__ == "__main__":
    main()
