import numpy as np

arr1 = np.load('../npy_products/HCS_intercept_lv_band1.npy')
arr2 = np.load('../npy_products/HCS_intercept_lv_band1_480.npy')

arr1_clipped = arr1[:, 0:10]
arr2_clipped = arr2[:, 10:20]

if np.array_equal(arr1_clipped, arr2_clipped):
    print("The files are identical.")
else:
    print("The files differ in shape or content.")

print(f"File 1 Shape: {arr1_clipped.shape}")
print(f"File 2 Shape: {arr2_clipped.shape}")

if arr1_clipped.shape != arr2_clipped.shape:
    print("❌ Shape Mismatch! You cannot compare these arrays directly.")

# This creates a boolean mask where True means the values are different
differences = (arr1_clipped != arr2_clipped)

# Get the indices (coordinates) of those differences
rows, cols = np.where(differences)

print(f"Found {len(rows)} differing elements.")

# Print the first 5 differences as examples
for i in range(min(5, len(rows))):
    r, c = rows[i], cols[i]
    print(f"At Row {r}, Col {c}: File1={arr1_clipped[r, c]}, File2={arr2_clipped[r, c]}")