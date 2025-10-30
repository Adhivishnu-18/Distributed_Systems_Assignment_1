import random
import sys

def generate_upper_triangular(n, low=-10, high=30):
    """Generate a nonsingular upper triangular matrix with alternating row signs."""
    matrix = [[0] * n for _ in range(n)]

    for i in range(n):
        for j in range(i, n):
            # Ensure diagonal is nonzero
            if i == j:
                val = 0
                while val == 0:
                    val = random.randint(low, high)
                matrix[i][j] = val
            else:
                matrix[i][j] = random.randint(low, high)

        # Alternate row sign flip
        if i % 2 == 1:
            matrix[i] = [-x for x in matrix[i]]

    return matrix

def save_matrix(matrix, filename="matrix.txt"):
    with open(filename, "w") as f:
        n = len(matrix)
        f.write(f"{n}\n")
        for row in matrix:
            f.write(" ".join(map(str, row)) + "\n")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 gen_matrix.py <n>")
        sys.exit(1)

    n = int(sys.argv[1])

    mat = generate_upper_triangular(n)
    save_matrix(mat, "matrix.txt")
    print(f"✅ Generated {n}x{n} nonsingular upper triangular matrix -> matrix.txt")
