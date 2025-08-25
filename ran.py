# ran.py
import random

def generate_features():
    return [round(random.uniform(0.0, 1.5), 4) for _ in range(27)]
