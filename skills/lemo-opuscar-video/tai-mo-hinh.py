"""Tải đúng phiên bản mô hình giọng đã thử cùng skill. HF_HOME do cai-dat.ps1 đặt."""
import os, pathlib
from huggingface_hub import snapshot_download
MODELS = {
    'pnnbao-ump/VieNeu-TTS-v3-Turbo': ('61b85e3d937fbbacb387714180e8182823512523', ['config.json', 'denoiser.onnx', 'speaker_encoder.onnx', 'onnx_update/*']),
    'OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX': ('ceff0d0749bfb3fa2d61149794ec6feef0d1e1ae', ['*.json', '*.onnx', '*.data']),
}
for repo, (rev, files) in MODELS.items():
    print('Tải', repo, flush=True)
    d = pathlib.Path(snapshot_download(repo, revision=rev, allow_patterns=files, token=False))
    ref = d.parents[1] / 'refs' / 'main'; ref.parent.mkdir(exist_ok=True); ref.write_text(rev)   # để chạy không cần mạng
print('Xong.')
