import os

# Pyodide runs single-threaded. Multi-threaded native KMeans sums in a different order and
# can flip borderline results (k=77: 0.9844 vs 0.9867), so the tests use one thread, too.
os.environ["OMP_NUM_THREADS"] = "1"
