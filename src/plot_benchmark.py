import os
import matplotlib.pyplot as plt

def generate_latency_plot():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "docs")
    os.makedirs(output_dir, exist_ok=True)
    
    # Latency numbers from the CPU benchmarks
    engines = ['PyTorch CPU', 'ONNX Runtime CPU']
    latencies = [30.21, 6.63]
    colors = ['#c62828', '#2e7d32'] # Crimson Red vs Forest Green
    
    # Modern styling
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
    
    bars = ax.bar(engines, latencies, color=colors, width=0.4, edgecolor='none', zorder=3)
    
    # Customizations
    ax.set_ylabel('Inference Latency (ms)', fontsize=11, fontweight='semibold', color='#333333')
    ax.set_title('Inference Latency Comparison on CPU (Lower is Better)', fontsize=12, fontweight='bold', pad=20, color='#1e4620')
    ax.set_ylim(0, 35)
    
    # Clean grid lines
    ax.grid(axis='y', linestyle='--', alpha=0.5, zorder=0)
    ax.grid(visible=False, axis='x')
    
    # Hide top and right spines
    for spine in ['top', 'right', 'left', 'bottom']:
        ax.spines[spine].set_visible(False)
        
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height:.2f} ms',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 5),  # 5 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10, fontweight='bold', color='#333333')
                    
    # Speedup annotation
    speedup = ((30.21 - 6.63) / 30.21) * 100
    ax.text(0.5, 20, f'{speedup:.1f}% Latency Reduction\n(approx. 4.5x faster throughput)', 
             ha='center', va='center', fontsize=10, fontweight='semibold',
             color='#1b5e20', bbox=dict(facecolor='#e8f5e9', edgecolor='#a5d6a7', boxstyle='round,pad=0.8'))
             
    plt.tight_layout()
    plot_path = os.path.join(output_dir, "latency_comparison.png")
    plt.savefig(plot_path, bbox_inches='tight')
    plt.close()
    print(f"Benchmark plot successfully saved to {plot_path}")

if __name__ == "__main__":
    generate_latency_plot()
