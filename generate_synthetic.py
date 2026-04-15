import pandas as pd
import numpy as np
import os
import time

def generate_synthetic_data(output_path, num_rows=600000):
    print(f"Generating {num_rows} rows of synthetic Edge-IIoTset data...")
    
    # 1. Generate core identifying columns (to be dropped by preprocessor)
    base_time = time.time()
    frame_times = [base_time + i * 0.001 for i in range(num_rows)]
    src_hosts = [f"192.168.1.{np.random.randint(1, 255)}" for _ in range(num_rows)]
    dst_hosts = [f"10.0.0.{np.random.randint(1, 255)}" for _ in range(num_rows)]
    src_macs = [f"00:1A:2B:3C:4D:{np.random.randint(10, 99):02x}" for _ in range(num_rows)]
    dst_macs = [f"00:5E:6F:70:81:{np.random.randint(10, 99):02x}" for _ in range(num_rows)]
    
    # 2. Generate features used by preprocessor
    # Standard ports
    common_ports = [80, 443, 53, 22, 23, 3389, 4444, 1883] # HTTP, HTTPS, DNS, SSH, Telnet, RDP, Metasploit, MQTT
    dst_ports = np.random.choice(common_ports, size=num_rows)
    src_ports = np.random.randint(1024, 65535, size=num_rows)
    
    # label: 10% anomalies
    labels = np.random.choice([0, 1], size=num_rows, p=[0.90, 0.10])
    
    # Base distributions
    packet_sizes = np.random.gamma(shape=2, scale=100, size=num_rows) # Mean ~200
    iats = np.random.exponential(scale=0.01, size=num_rows) # Mean 10ms
    packet_counts = np.random.poisson(lam=10, size=num_rows)
    entropies = np.random.uniform(1.0, 4.0, size=num_rows)
    energies = np.random.uniform(10, 100, size=num_rows)
    
    # Inject anomaly patterns
    anomaly_indices = np.where(labels == 1)[0]
    
    # DDoS patterns: high packet count, very low IAT, specific ports
    ddos_idx = anomaly_indices[:len(anomaly_indices)//2]
    packet_counts[ddos_idx] = np.random.poisson(lam=500, size=len(ddos_idx))
    iats[ddos_idx] = np.random.exponential(scale=0.0001, size=len(ddos_idx))
    dst_ports[ddos_idx] = 80 # Targeted attack
    
    # Information gathering: Scanning many ports
    scan_idx = anomaly_indices[len(anomaly_indices)//2:]
    dst_ports[scan_idx] = np.random.randint(1, 65535, size=len(scan_idx))
    entropies[scan_idx] = np.random.uniform(5.0, 8.0, size=len(scan_idx))
    energies[scan_idx] = np.random.uniform(200, 500, size=len(scan_idx))
    
    # Construct DataFrame
    df = pd.DataFrame({
        "frame.time": frame_times,
        "ip.src_host": src_hosts,
        "ip.dst_host": dst_hosts,
        "arp.src.hw_mac": src_macs,
        "arp.dst.hw_mac": dst_macs,
        "src_port": src_ports,
        "dst_port": dst_ports,
        "packet_size": packet_sizes,
        "inter_arrival_time": iats,
        "packet_count_5s": packet_counts,
        "spectral_entropy": entropies,
        "frequency_band_energy": energies,
        "label": labels
    })
    
    print(f"Saving to {output_path}...")
    df.to_csv(output_path, index=False)
    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Final file size: {size_mb:.2f} MB")

if __name__ == "__main__":
    output = "/home/krish-agarwal/NIS_project/edge_iiot_synthetic.csv"
    generate_synthetic_data(output)
