"""
Toy cryptography attack demo with a 4-bit key.

This script compares:
1) Classical brute-force key search
2) Quantum key search using Grover's algorithm (Qiskit)

The crypto system is intentionally simple:
- Plaintext and key are 4-bit binary strings.
- Encryption is XOR: ciphertext = plaintext XOR key.
"""
from __future__ import annotations
import argparse
import random

try:
    from qiskit import QuantumCircuit, transpile
    from qiskit_aer import AerSimulator
    from qiskit.visualization import plot_histogram
    import matplotlib.pyplot as plt

    HAS_QISKIT = True
except ModuleNotFoundError:
    # Allow the classical demo to run even if quantum dependencies are missing.
    HAS_QISKIT = False


def xor_bits(a: str, b: str) -> str:
    """Return bitwise XOR of two equal-length binary strings."""
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def is_4bit_binary(value: str) -> bool:
    """Return True if value is exactly 4 bits made of 0/1."""
    return len(value) == 4 and all(ch in {"0", "1"} for ch in value)


def parse_args():
    """Parse command-line options."""
    parser = argparse.ArgumentParser(
        description="Toy 4-bit XOR cryptography attack with classical and Grover search."
    )
    parser.add_argument(
        "--key",
        default="1010",
        help="4-bit secret key (default: 1010)",
    )
    parser.add_argument(
        "--plaintext",
        default="1101",
        help="4-bit plaintext (default: 1101)",
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=1024,
        help="Number of simulator shots for Grover measurement (default: 1024)",
    )
    parser.add_argument(
        "--trials",
        type=int,
        default=1,
        help="Number of random attack trials to run (default: 1)",
    )
    args = parser.parse_args()

    if not is_4bit_binary(args.key):
        parser.error("--key must be a 4-bit binary string like 1010")
    if not is_4bit_binary(args.plaintext):
        parser.error("--plaintext must be a 4-bit binary string like 1101")
    if args.shots <= 0:
        parser.error("--shots must be a positive integer")
    if args.trials <= 0:
        parser.error("--trials must be a positive integer")

    return args


def encrypt(plaintext: str, key: str) -> str:
    """Toy encryption: ciphertext = plaintext XOR key."""
    return xor_bits(plaintext, key)


def decrypt(ciphertext: str, key: str) -> str:
    """Toy decryption for XOR is identical to encryption."""
    return xor_bits(ciphertext, key)


def classical_bruteforce(ciphertext: str, expected_plaintext: str, verbose: bool = True):
    """
    Try all 16 keys (0000 -> 1111) and return the matching key.
    Prints each step for learning purposes.
    """
    if verbose:
        print("\n=== Classical Brute Force Search ===")
    attempts = 0

    for key_int in range(16):
        attempts += 1
        key_bits = format(key_int, "04b")
        candidate_plaintext = decrypt(ciphertext, key_bits)
        if verbose:
            print(
                f"Attempt {attempts:2d}: key={key_bits} -> decrypted={candidate_plaintext}"
            )

        if candidate_plaintext == expected_plaintext:
            if verbose:
                print(f"\nClassical result: secret key found = {key_bits}")
                print(f"Total attempts: {attempts}")
            return key_bits, attempts

    if verbose:
        print("No key found (this should not happen in this toy example).")
    return None, attempts


def apply_oracle_mark_key_4bit(circuit: QuantumCircuit, key_qubits, marked_key: str):
    """
    Oracle for Grover search on 4 qubits.

    It adds a phase flip only for the basis state equal to `marked_key`.
    Technique:
    1) Flip qubits where marked bit is 0 (X gates) so target becomes |1111>
    2) Apply multi-controlled Z on |1111>
    3) Undo the X gates
    """
    # Map target state to |1111>
    for i, bit in enumerate(marked_key):
        if bit == "0":
            circuit.x(key_qubits[i])

    # Phase flip on |1111> using H-MCX-H (turn MCX into MCZ)
    circuit.h(key_qubits[-1])
    circuit.mcx(key_qubits[:-1], key_qubits[-1])
    circuit.h(key_qubits[-1])

    # Uncompute mapping
    for i, bit in enumerate(marked_key):
        if bit == "0":
            circuit.x(key_qubits[i])


def apply_diffusion_4bit(circuit: QuantumCircuit, key_qubits):
    """
    Standard Grover diffusion operator for 4 qubits.

    D = H^n X^n (phase flip on |1111>) X^n H^n
    """
    circuit.h(key_qubits)
    circuit.x(key_qubits)

    circuit.h(key_qubits[-1])
    circuit.mcx(key_qubits[:-1], key_qubits[-1])
    circuit.h(key_qubits[-1])

    circuit.x(key_qubits)
    circuit.h(key_qubits)


def run_grover_for_key(marked_key: str, shots: int = 1024):
    """
    Run Grover search over 4-qubit key space for one marked key.
    Returns the circuit and measurement counts.
    """
    n = 4
    grover_circuit = QuantumCircuit(n, n)

    # Start in uniform superposition over all 16 keys
    grover_circuit.h(range(n))

    # For N=16 and one marked state, ~pi/4*sqrt(16)=~3 iterations
    iterations = 3
    for _ in range(iterations):
        apply_oracle_mark_key_4bit(grover_circuit, list(range(n)), marked_key)
        apply_diffusion_4bit(grover_circuit, list(range(n)))

    # Measure qubits to classical bits
    grover_circuit.measure(range(n), range(n))

    simulator = AerSimulator()
    compiled = transpile(grover_circuit, simulator)
    result = simulator.run(compiled, shots=shots).result()
    counts = result.get_counts()
    return grover_circuit, counts


def main():
    args = parse_args()

    if args.trials > 1:
        run_batch_trials(args.trials, args.shots)
        return

    # Secret setup (attacker knows plaintext and ciphertext in this toy setting)
    secret_key = args.key
    plaintext = args.plaintext
    ciphertext = encrypt(plaintext, secret_key)

    print("=== Toy 4-bit XOR Encryption ===")
    print(f"Plaintext : {plaintext}")
    print(f"Secret key: {secret_key}")
    print(f"Ciphertext: {ciphertext}")

    # A) Classical brute-force attack
    found_classical, attempts = classical_bruteforce(ciphertext, plaintext)

    # B) Quantum search with Grover's algorithm
    if HAS_QISKIT:
        print("\n=== Quantum Search with Grover's Algorithm ===")
        print("Building oracle and diffusion operator for 4-qubit key space...")
        grover_circuit, counts = run_grover_for_key(secret_key, shots=args.shots)

        most_likely = max(counts, key=counts.get)
        print(f"Quantum most likely key: {most_likely}")
        print("Measurement counts:")
        print(counts)

        # Draw quantum circuit
        print("\nDrawing quantum circuit to grover_circuit.png ...")
        circuit_fig = grover_circuit.draw(output="mpl", fold=-1)
        circuit_fig.savefig("grover_circuit.png", bbox_inches="tight")

        # Draw histogram
        print("Drawing histogram to measurement_histogram.png ...")
        hist_fig = plot_histogram(counts, title="Grover Search Measurement Results")
        hist_fig.savefig("measurement_histogram.png", bbox_inches="tight")

        # Also show plots interactively when possible
        plt.show()

        print("\nFiles generated:")
        print("- grover_circuit.png")
        print("- measurement_histogram.png")
        print("\nDone.")
    else:
        print("\n=== Quantum Search with Grover's Algorithm ===")
        print("Skipped: Qiskit is not installed in this environment.")
        print("Install dependencies, then run again to execute Grover search:")
        print("  pip install -r requirements.txt")


def run_batch_trials(num_trials: int, shots: int):
    """Run multiple random toy attacks and summarize performance."""
    print("=== Batch Mode: Multiple Random Trials ===")
    print(f"Trials: {num_trials}")
    print(f"Shots per quantum run: {shots}")
    print("Each trial uses a random 4-bit plaintext and random 4-bit key.")

    classical_attempts_total = 0
    quantum_successes = 0

    for trial in range(1, num_trials + 1):
        secret_key = format(random.randrange(16), "04b")
        plaintext = format(random.randrange(16), "04b")
        ciphertext = encrypt(plaintext, secret_key)

        found_classical, attempts = classical_bruteforce(
            ciphertext, plaintext, verbose=False
        )
        classical_attempts_total += attempts

        line = (
            f"Trial {trial:2d}: plaintext={plaintext} ciphertext={ciphertext} "
            f"key={secret_key} classical_found={found_classical} attempts={attempts}"
        )

        if HAS_QISKIT:
            _, counts = run_grover_for_key(secret_key, shots=shots)
            quantum_guess = max(counts, key=counts.get)
            quantum_ok = quantum_guess == secret_key
            if quantum_ok:
                quantum_successes += 1
            line += f" quantum_guess={quantum_guess} quantum_correct={quantum_ok}"

        print(line)

    avg_attempts = classical_attempts_total / num_trials
    print("\n=== Batch Summary ===")
    print(f"Classical average attempts: {avg_attempts:.2f} (out of max 16)")

    if HAS_QISKIT:
        success_rate = 100.0 * quantum_successes / num_trials
        print(
            f"Grover top-result success rate: {quantum_successes}/{num_trials} "
            f"({success_rate:.1f}%)"
        )
    else:
        print("Grover summary skipped: Qiskit not installed.")


if __name__ == "__main__":
    main()
