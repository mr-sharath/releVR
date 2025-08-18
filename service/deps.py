# service/deps.py
import os, os.path as p, logging
import numpy as np
from dotenv import load_dotenv
load_dotenv()

MODEL_NAME = os.getenv("EMBED_MODEL_NAME", "BAAI/bge-small-en-v1.5")
ONNX_DIR   = os.getenv("ONNX_DIR", "./onnx-bge-small-int8")

_tokenizer = None
_sess = None
_st_model = None
_use_onnx = False

def _try_load_onnx():
    """Load ONNX if model file exists; otherwise keep PyTorch path."""
    global _tokenizer, _sess, _use_onnx
    try:
        model_path = p.join(ONNX_DIR, "model.onnx")
        if not p.exists(model_path):
            logging.info(f"ONNX model not found at {model_path}; using PyTorch")
            return
        import onnxruntime as ort
        from transformers import AutoTokenizer
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        _sess = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
        _use_onnx = True
        logging.info(f"Using ONNX Runtime model: {model_path}")
    except Exception as e:
        logging.warning(f"ONNX load failed, falling back to PyTorch: {e}")
        _use_onnx = False

def _load_st():
    global _st_model
    if _st_model is None:
        from sentence_transformers import SentenceTransformer
        _st_model = SentenceTransformer(MODEL_NAME, trust_remote_code=True)
        _st_model.max_seq_length = 256

def _l2norm(v: np.ndarray) -> np.ndarray:
    return v / (np.linalg.norm(v, ord=2, axis=-1, keepdims=True) + 1e-12)

def _mean_pool(last_hidden: np.ndarray, attention_mask: np.ndarray) -> np.ndarray:
    """
    last_hidden: [B, T, H], attention_mask: [B, T]
    returns [B, H] mean-pooled (mask-aware)
    """
    mask = attention_mask.astype(np.float32)[:, :, None]  # [B,T,1]
    summed = (last_hidden * mask).sum(axis=1)             # [B,H]
    count = mask.sum(axis=1).clip(min=1.0)                # [B,1]
    return summed / count

def embed_query(text: str) -> np.ndarray:
    # Prefer ONNX if model file exists
    if _sess is None and _tokenizer is None and not _use_onnx:
        _try_load_onnx()

    if _use_onnx and _sess is not None:
        toks = _tokenizer([text], padding=True, truncation=True, max_length=256, return_tensors="np")
        outputs = _sess.run(None, {k: v for k, v in toks.items()})
        last_hidden = outputs[0]                                  # [B,T,H]
        pooled = _mean_pool(last_hidden, toks["attention_mask"])  # [B,H]
        vec = _l2norm(pooled.astype(np.float32))[0]               # [H]
        return vec.reshape(-1).astype(np.float32)                 # force 1-D

    # Fallback: PyTorch
    _load_st()
    vec = _st_model.encode([text], normalize_embeddings=True, convert_to_numpy=True)[0]  # [H]
    return np.asarray(vec, dtype=np.float32).reshape(-1)                                  # force 1-D
