"""
Sound Generator for Ping Pong Game
Run this file ONCE to create the required .wav files.
"""

import wave
import math
import os

def generate_beep(filename, frequency, duration_ms=100, sample_rate=44100):
    """
    Generate a simple beep sound and save as WAV file
    
    Args:
        filename: Output WAV file path
        frequency: Frequency of the beep in Hz
        duration_ms: Duration in milliseconds
        sample_rate: Sample rate (default 44100 Hz)
    """
    num_samples = int((duration_ms / 1000.0) * sample_rate)
    
    # Generate sine wave samples
    samples = []
    for i in range(num_samples):
        time = i / sample_rate
        # Sine wave
        amplitude = math.sin(2 * math.pi * frequency * time)
        
        # Apply envelope to avoid clicks (fade in/out)
        if i < num_samples * 0.1:  # Fade in (10%)
            amplitude *= i / (num_samples * 0.1)
        elif i > num_samples * 0.9:  # Fade out (10%)
            amplitude *= (num_samples - i) / (num_samples * 0.1)
        
        # Convert to 16-bit integer
        sample = int(amplitude * 32767)
        samples.append(sample)
    
    # Write to WAV file
    with wave.open(filename, 'wb') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        
        # Convert samples to bytes and write
        for sample in samples:
            wav_file.writeframes(sample.to_bytes(2, byteorder='little', signed=True))

if __name__ == "__main__":
    # Create the 'assets' directory if it doesn't exist
    ASSETS_DIR = "assets"
    if not os.path.exists(ASSETS_DIR):
        os.makedirs(ASSETS_DIR)
        print(f"Created directory: {ASSETS_DIR}")

    print("\nGenerating sound files into 'assets' folder...")
    
    # Generate different sounds and save them inside the 'assets' folder
    generate_beep(os.path.join(ASSETS_DIR, "paddle_hit.wav"), 440, duration_ms=80)
    generate_beep(os.path.join(ASSETS_DIR, "wall_bounce.wav"), 330, duration_ms=60)
    generate_beep(os.path.join(ASSETS_DIR, "score.wav"), 523, duration_ms=150)
    
    print("✓ paddle_hit.wav created (440 Hz)")
    print("✓ wall_bounce.wav created (330 Hz)")
    print("✓ score.wav created (523 Hz)")
    print("\nSound files generated successfully!")