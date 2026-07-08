import os
import time
import torch
import numpy as np
import onnxruntime as ort
from models import get_model

def run_benchmark(num_samples: int = 100):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models")
    pytorch_path = os.path.join(models_dir, "FasalDacsaab_best.pth")
    onnx_path = os.path.join(models_dir, "FasalDacsaab_best.onnx")
    
    assert os.path.exists(pytorch_path), "PyTorch checkpoint not found. Run training first."
    assert os.path.exists(onnx_path), "ONNX model not found. Run export_onnx.py first."
    
    print("====================================================")
    print("           FASALDACSAAB LATENCY BENCHMARK           ")
    print("====================================================")
    
    # 1. Load PyTorch model
    checkpoint = torch.load(pytorch_path, map_location=torch.device('cpu'))
    backbone = checkpoint.get("backbone", "mobilenet_v3_large")
    num_classes = checkpoint.get("num_classes", len(checkpoint.get("classes", [])))
    
    pytorch_model = get_model(backbone, num_classes=num_classes, pretrained=False)
    pytorch_model.load_state_dict(checkpoint["model_state_dict"])
    pytorch_model.eval()
    
    # 2. Load ONNX Runtime model
    ort_session = ort.InferenceSession(onnx_path)
    
    # 3. Create mock/dummy data
    dummy_inputs = np.random.randn(num_samples, 3, 224, 224).astype(np.float32)
    
    # 4. Profile PyTorch model
    print(f"Benchmarking PyTorch (CPU) over {num_samples} samples...")
    pytorch_latencies = []
    
    # Warmup
    with torch.no_grad():
        _ = pytorch_model(torch.from_numpy(dummy_inputs[0:1]))
        
    for i in range(num_samples):
        x = torch.from_numpy(dummy_inputs[i:i+1])
        start = time.perf_counter()
        with torch.no_grad():
            _ = pytorch_model(x)
        pytorch_latencies.append((time.perf_counter() - start) * 1000) # milliseconds
        
    pytorch_avg = np.mean(pytorch_latencies)
    pytorch_std = np.std(pytorch_latencies)
    pytorch_p95 = np.percentile(pytorch_latencies, 95)
    pytorch_throughput = 1000.0 / pytorch_avg
    
    # 5. Profile ONNX model
    print(f"Benchmarking ONNX Runtime (CPU) over {num_samples} samples...")
    onnx_latencies = []
    input_name = ort_session.get_inputs()[0].name
    
    # Warmup
    _ = ort_session.run(None, {input_name: dummy_inputs[0:1]})
    
    for i in range(num_samples):
        x = dummy_inputs[i:i+1]
        start = time.perf_counter()
        _ = ort_session.run(None, {input_name: x})
        onnx_latencies.append((time.perf_counter() - start) * 1000) # milliseconds
        
    onnx_avg = np.mean(onnx_latencies)
    onnx_std = np.std(onnx_latencies)
    onnx_p95 = np.percentile(onnx_latencies, 95)
    onnx_throughput = 1000.0 / onnx_avg
    
    # 6. Verify outputs equivalence
    sample_input = dummy_inputs[0:1]
    with torch.no_grad():
        pytorch_out = pytorch_model(torch.from_numpy(sample_input)).numpy()
    onnx_out = ort_session.run(None, {input_name: sample_input})[0]
    
    max_diff = np.max(np.abs(pytorch_out - onnx_out))
    
    print("\n----------------------------------------------------")
    print("                BENCHMARK RESULTS                   ")
    print("----------------------------------------------------")
    print(f"PyTorch CPU Average Latency:  {pytorch_avg:.2f} ms ± {pytorch_std:.2f} ms")
    print(f"PyTorch CPU 95th Percentile:  {pytorch_p95:.2f} ms")
    print(f"PyTorch CPU Throughput:       {pytorch_throughput:.1f} imgs/sec")
    print("")
    print(f"ONNX Runtime CPU Avg Latency: {onnx_avg:.2f} ms ± {onnx_std:.2f} ms")
    print(f"ONNX Runtime CPU 95th Pctl:   {onnx_p95:.2f} ms")
    print(f"ONNX Runtime CPU Throughput:  {onnx_throughput:.1f} imgs/sec")
    print("----------------------------------------------------")
    print(f"Logit equivalence max diff:  {max_diff:.2e}")
    
    latency_reduction = ((pytorch_avg - onnx_avg) / pytorch_avg) * 100
    print(f"ONNX Runtime Latency Speedup: {latency_reduction:.1f}% reduction")
    print("====================================================")

if __name__ == "__main__":
    run_benchmark()
