"""
Demo Dataset Generator for Q-SAND
===================================
Generates a realistic Edge-IIoT-style dataset with carefully crafted
attack phases that showcase QTTA's dynamic threshold adaptation.

The dataset has 5 temporal phases designed to tell a compelling story:
  Phase 1: Normal traffic        (QTTA stays conservative — high threshold)
  Phase 2: Slow recon scan       (QTTA starts lowering threshold)
  Phase 3: Full DDoS attack      (QTTA at maximum sensitivity — low threshold)
  Phase 4: Attack subsides       (QTTA gradually recovers — threshold rises)
  Phase 5: Stealth exfiltration  (QTTA catches what static threshold misses)

Key design: ~15% anomaly rate (realistic), with anomalies concentrated in
temporal bursts so QTTA shows clear threshold variation across phases.
"""

import pandas as pd
import numpy as np
import time
import os

np.random.seed(42)

NUM_ROWS = 5000


def generate_normal_traffic(n):
    """Benign IoT/edge traffic: standard web, DNS, MQTT."""
    return pd.DataFrame({
        "src_port": np.random.randint(1024, 65535, n),
        "dst_port": np.random.choice([80, 443, 53, 1883, 8080], n, p=[0.3, 0.35, 0.15, 0.1, 0.1]),
        "packet_size": np.random.gamma(2, 80, n).clip(40, 1500),
        "inter_arrival_time": np.random.exponential(0.05, n).clip(0.001, 2.0),
        "packet_count_5s": np.random.poisson(8, n).clip(1, 40),
        "spectral_entropy": np.random.normal(2.5, 0.4, n).clip(1.0, 4.0),
        "frequency_band_energy": np.random.normal(50, 15, n).clip(10, 120),
        "mean_packet_size": np.random.gamma(2, 75, n).clip(40, 1200),
        "label": np.zeros(n, dtype=int),
    })


def generate_recon_scan(n):
    """Reconnaissance / port scanning: diverse ports, elevated entropy."""
    return pd.DataFrame({
        "src_port": np.random.randint(1024, 65535, n),
        "dst_port": np.random.randint(1, 65535, n),
        "packet_size": np.random.normal(60, 10, n).clip(40, 200),
        "inter_arrival_time": np.random.exponential(0.005, n).clip(0.0001, 0.1),
        "packet_count_5s": np.random.poisson(80, n).clip(20, 300),
        "spectral_entropy": np.random.normal(5.5, 0.8, n).clip(3.5, 8.0),
        "frequency_band_energy": np.random.normal(200, 60, n).clip(80, 500),
        "mean_packet_size": np.random.normal(58, 8, n).clip(40, 150),
        "label": np.ones(n, dtype=int),
    })


def generate_ddos(n):
    """DDoS flood: massive packet counts, tiny inter-arrival, port 80 target."""
    return pd.DataFrame({
        "src_port": np.random.randint(1024, 65535, n),
        "dst_port": np.full(n, 80),
        "packet_size": np.random.normal(1200, 200, n).clip(500, 1500),
        "inter_arrival_time": np.random.exponential(0.0002, n).clip(0.00001, 0.005),
        "packet_count_5s": np.random.poisson(500, n).clip(100, 2000),
        "spectral_entropy": np.random.normal(6.5, 0.5, n).clip(4.5, 8.0),
        "frequency_band_energy": np.random.normal(400, 80, n).clip(200, 700),
        "mean_packet_size": np.random.normal(1100, 150, n).clip(400, 1500),
        "label": np.ones(n, dtype=int),
    })


def generate_stealth_exfil(n):
    """
    Low-and-slow data exfiltration: looks almost normal but with subtle tells.
    Features are shifted just enough that the model produces uncertain scores
    (0.35–0.55 range) — right around the static threshold boundary.
    """
    return pd.DataFrame({
        "src_port": np.random.randint(1024, 65535, n),
        "dst_port": np.random.choice([443, 8443, 4443], n),
        "packet_size": np.random.normal(300, 50, n).clip(100, 600),
        "inter_arrival_time": np.random.exponential(0.02, n).clip(0.001, 0.5),
        "packet_count_5s": np.random.poisson(18, n).clip(5, 55),
        "spectral_entropy": np.random.normal(3.5, 0.5, n).clip(2.0, 5.0),
        "frequency_band_energy": np.random.normal(90, 20, n).clip(40, 180),
        "mean_packet_size": np.random.normal(280, 45, n).clip(100, 550),
        "label": np.ones(n, dtype=int),
    })


def main():
    print("=" * 60)
    print("Q-SAND Demo Dataset Generator")
    print("=" * 60)

    # --- Phase 1: Normal baseline (55%) ---
    print("\n[Phase 1] Generating normal baseline traffic...")
    normal1 = generate_normal_traffic(2750)

    # --- Phase 2: Reconnaissance scan (5%) ---
    print("[Phase 2] Generating reconnaissance scan traffic...")
    recon = generate_recon_scan(250)

    # --- Phase 3: DDoS attack (5%) ---
    print("[Phase 3] Generating DDoS flood traffic...")
    ddos = generate_ddos(250)

    # --- Phase 4: Recovery — back to normal (25%) ---
    print("[Phase 4] Generating post-attack normal recovery...")
    normal2 = generate_normal_traffic(1250)

    # --- Phase 5: Stealth exfiltration (10%) ---
    print("[Phase 5] Generating stealth exfiltration traffic...")
    stealth = generate_stealth_exfil(500)

    # Concatenate in temporal order (critical for QTTA demo)
    df = pd.concat([normal1, recon, ddos, normal2, stealth], ignore_index=True)

    # Add metadata columns (dropped by preprocessor but expected in CSV format)
    base_time = time.time()
    n = len(df)
    df.insert(0, "frame.time", [base_time + i * 0.001 for i in range(n)])
    df.insert(1, "ip.src_host", [f"192.168.1.{np.random.randint(1, 255)}" for _ in range(n)])
    df.insert(2, "ip.dst_host", [f"10.0.0.{np.random.randint(1, 255)}" for _ in range(n)])
    df.insert(3, "arp.src.hw_mac", [f"00:1A:2B:3C:4D:{np.random.randint(10,99):02x}" for _ in range(n)])
    df.insert(4, "arp.dst.hw_mac", [f"00:5E:6F:70:81:{np.random.randint(10,99):02x}" for _ in range(n)])

    # Save
    output_path = os.path.join(os.path.dirname(__file__), "demo_dataset.csv")
    df.to_csv(output_path, index=False)
    size_mb = os.path.getsize(output_path) / (1024 * 1024)

    total_anomaly = int(df["label"].sum())
    total_normal = len(df) - total_anomaly

    print(f"\n{'=' * 60}")
    print(f"Dataset saved: {output_path}")
    print(f"Size: {size_mb:.2f} MB  |  Rows: {len(df)}")
    print(f"{'=' * 60}")
    print(f"\nClass distribution:")
    print(f"  Normal (0):  {total_normal:,}  ({total_normal/len(df)*100:.1f}%)")
    print(f"  Anomaly (1): {total_anomaly:,}  ({total_anomaly/len(df)*100:.1f}%)")
    print(f"\nPhase breakdown (in temporal order):")
    print(f"  Phase 1: Normal baseline     — rows 0–2749      (2750 rows, benign)")
    print(f"  Phase 2: Recon scan          — rows 2750–2999   (250 rows, attacks)")
    print(f"  Phase 3: DDoS flood          — rows 3000–3249   (250 rows, attacks)")
    print(f"  Phase 4: Recovery / normal   — rows 3250–4499   (1250 rows, benign)")
    print(f"  Phase 5: Stealth exfiltration— rows 4500–4999   (500 rows, subtle attacks)")
    print(f"\nExpected QTTA behavior on test set:")
    print(f"  • Phase 1: threshold HIGH (~0.50) — no false alarms")
    print(f"  • Phase 2-3: threshold DROPS as alert pressure builds")
    print(f"  • Phase 4: threshold RECOVERS gradually over ~50 packets")
    print(f"  • Phase 5: QTTA catches stealth packets that static misses!")


if __name__ == "__main__":
    main()

