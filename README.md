# Toy Cryptography Attack with Grover's Algorithm (Qiskit)

This project demonstrates a simple key-recovery attack on a **4-bit XOR encryption** system using:

1. **Classical brute-force search** (tries all 16 keys)
2. **Quantum search with Grover's Algorithm** (searches the same 16-key space)

## Project Structure

- `main.py` - main program (encryption, classical search, Grover search, plots)
- `requirements.txt` - Python dependencies
- `README.md` - setup and usage guide

## How to Install Qiskit on Ubuntu

### 1) Install Python tools

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

### 2) Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3) Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## How to Run

```bash
python main.py
```

Custom inputs:

```bash
python main.py --key 0110 --plaintext 0011 --shots 512
```

Batch mode (random trials):

```bash
python main.py --trials 20 --shots 1024
```

The program will print:

- The plaintext, secret key, and encrypted message
- Classical brute-force attempts and total attempts
- Quantum search result (most likely key)
- Full measurement counts from the simulator

If Qiskit is not installed, the script still runs the classical brute-force demo and prints a clear message that the quantum section was skipped.

In batch mode (`--trials > 1`), the script runs random plaintext/key pairs and prints:

- Per-trial classical attempts
- Per-trial Grover top guess and correctness (when Qiskit is available)
- Summary with classical average attempts and Grover success rate

It will also generate:

- `grover_circuit.png` - quantum circuit diagram
- `measurement_histogram.png` - histogram of measurement counts

## Brief Explanation of Grover's Algorithm

Grover's algorithm searches an unsorted space faster than classical brute force.

- Classical search over 16 keys may need up to 16 tries.
- Grover amplifies the probability of the correct key using repeated steps:
  - **Oracle**: marks the correct key with a phase flip
  - **Diffusion operator**: amplifies the marked state's amplitude

For a 4-qubit space (16 states) with one correct key, about **3 Grover iterations** is near optimal.

## Notes for Beginners

- This is a **toy demo** for learning quantum computing ideas.
- Real cryptography uses much larger keys and stronger algorithms.
- The oracle is built here as if we already know which key should be marked, so we can focus on understanding Grover's workflow.
