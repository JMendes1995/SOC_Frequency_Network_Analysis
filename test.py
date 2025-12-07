import numpy as np
import matplotlib.pyplot as plt
from scipy.fft import fft, fftfreq
from scapy.all import rdpcap, IP
import pandas as pd
import random

# --- CONFIGURATION ---
USE_MOCK_DATA = True  # Set to False to use real PCAP files
PCAP_FILE_PATH = "traffic.pcap" # Path to your real .pcap file if USE_MOCK_DATA is False
TARGET_IP = "192.168.1.105" # The IP you want to analyze in the PCAP
SAMPLING_RATE = 10.0 # Hz (samples per second for the time-series binning)

def generate_mock_data():
    """
    Generates two datasets:
    1. A 'Low & Slow' C2 Beacon: Regular pulses hidden in noise.
    2. A 'Loud' DDoS Flood: High volume chaotic traffic.
    """
    duration = 100 # seconds
    t = np.linspace(0, duration, int(duration * SAMPLING_RATE))
    
    # --- SCENARIO 1: C2 BEACON (Low & Slow) ---
    # Signal: A beacon every 5 seconds (0.2 Hz)
    beacon_freq = 0.2 
    # Create the beacon signal (Sine wave represents the regularity)
    c2_signal = 3 * np.sin(2 * np.pi * beacon_freq * t)
    # Add random background noise (Normal internet traffic)
    noise = np.random.normal(0, 1.5, t.shape)
    # Attackers add "Jitter" (random delays), simulated here by the noise slightly obscuring the wave
    c2_traffic = c2_signal + noise 
    # Shift up so packet counts aren't negative
    c2_traffic = np.abs(c2_traffic) 

    # --- SCENARIO 2: DDOS ATTACK (Loud) ---
    # Signal: Massive DC offset (constant flood) + high frequency chaotic noise
    ddos_base = 50 # Base level of high traffic
    ddos_noise = np.random.normal(0, 10, t.shape) # Huge variance
    ddos_traffic = ddos_base + ddos_noise
    ddos_traffic = np.abs(ddos_traffic)

    return t, c2_traffic, ddos_traffic

def read_pcap_data(filepath, target_ip):
    """
    Reads a real PCAP and converts packet arrivals into a Time Series (Packets per 0.1s).
    """
    print(f"Reading {filepath}...")
    packets = rdpcap(filepath)
    
    timestamps = []
    for pkt in packets:
        if IP in pkt:
            # Filter for traffic to/from our target
            if pkt[IP].src == target_ip or pkt[IP].dst == target_ip:
                timestamps.append(pkt.time)
    
    if not timestamps:
        raise ValueError("No packets found for target IP!")

    # Normalize timestamps to start at 0
    start_time = timestamps[0]
    timestamps = [float(ts - start_time) for ts in timestamps]
    
    # Binning: Count packets per time bin (Resampling to fixed rate)
    duration = max(timestamps)
    bins = int(duration * SAMPLING_RATE)
    
    # Create histogram (counts per bin)
    counts, _ = np.histogram(timestamps, bins=bins)
    
    # Create time axis
    t = np.linspace(0, duration, bins)
    return t, counts

def perform_fft(traffic_data, sampling_rate):
    """
    Applies Fast Fourier Transform to convert Time Domain -> Frequency Domain
    """
    N = len(traffic_data)
    yf = fft(traffic_data)
    xf = fftfreq(N, 1 / sampling_rate)
    
    # Return only the positive half of the spectrum
    return xf[:N//2], 2.0/N * np.abs(yf[0:N//2])

# --- MAIN EXECUTION ---

if USE_MOCK_DATA:
    print("--- RUNNING IN MOCK DATA MODE ---")
    t, c2_data, ddos_data = generate_mock_data()
else:
    # If using real data, you would load two different files to compare
    # This block is a placeholder for your logic
    print("--- RUNNING IN REAL PCAP MODE ---")
    # t, c2_data = read_pcap_data("c2_sample.pcap", TARGET_IP)
    # _, ddos_data = read_pcap_data("ddos_sample.pcap", TARGET_IP)
    pass

# Perform FFT on both
xf_c2, yf_c2 = perform_fft(c2_data, SAMPLING_RATE)
xf_ddos, yf_ddos = perform_fft(ddos_data, SAMPLING_RATE)

# --- VISUALIZATION ---
fig, axs = plt.subplots(2, 2, figsize=(14, 10))
plt.subplots_adjust(hspace=0.4)

# Plot 1: C2 Time Domain
axs[0, 0].plot(t[:200], c2_data[:200], color='green') # Show first 20 seconds
axs[0, 0].set_title("Scenario A: C2 Traffic (Time Domain)")
axs[0, 0].set_xlabel("Time (s)")
axs[0, 0].set_ylabel("Packet Count")
axs[0, 0].grid(True)

# Plot 2: C2 Frequency Domain (The Result)
axs[0, 1].plot(xf_c2, yf_c2, color='green')
axs[0, 1].set_title("Scenario A: C2 Frequency Spectrum (FFT)")
axs[0, 1].set_xlabel("Frequency (Hz)")
axs[0, 1].set_ylabel("Magnitude")
axs[0, 1].set_xlim(0, 1.0) # Zoom in on low frequencies
axs[0, 1].annotate('BEACON DETECTED\n(0.2 Hz = 5s Interval)', xy=(0.2, max(yf_c2[1:])), xytext=(0.4, max(yf_c2[1:])),
             arrowprops=dict(facecolor='black', shrink=0.05))
axs[0, 1].grid(True)

# Plot 3: DDoS Time Domain
axs[1, 0].plot(t[:200], ddos_data[:200], color='red')
axs[1, 0].set_title("Scenario B: DDoS Traffic (Time Domain)")
axs[1, 0].set_xlabel("Time (s)")
axs[1, 0].set_ylabel("Packet Count")
axs[1, 0].grid(True)

# Plot 4: DDoS Frequency Domain
axs[1, 1].plot(xf_ddos, yf_ddos, color='red')
axs[1, 1].set_title("Scenario B: DDoS Frequency Spectrum (FFT)")
axs[1, 1].set_xlabel("Frequency (Hz)")
axs[1, 1].set_ylabel("Magnitude")
axs[1, 1].set_xlim(0, 5.0)
axs[1, 1].annotate('High DC Offset\n(Broadband Noise)', xy=(0, max(yf_ddos)), xytext=(1, max(yf_ddos)/2),
             arrowprops=dict(facecolor='black', shrink=0.05))
axs[1, 1].grid(True)

plt.show()