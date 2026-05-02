import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import sys

def test_setup():
    print(f"Python Version: {sys.version}")
    
    # Numpy Test
    arr = np.array([1, 2, 3, 4, 5])
    print(f"Numpy: Array successfully created. Mean: {arr.mean()}")
    
    # Pandas Test
    df = pd.DataFrame({'A': [1, 2], 'B': [3, 4]})
    print("Pandas: DataFrame successfully created:")
    print(df)
    
    # Scikit-Learn Test
    X = np.array([[1, 1], [1, 2], [2, 2], [2, 3]])
    y = np.dot(X, np.array([1, 2])) + 3
    model = LinearRegression().fit(X, y)
    print(f"Scikit-Learn: Model trained. Score: {model.score(X, y)}")
    
    print("\nEnvironment configured correctly!")

if __name__ == "__main__":
    test_setup()
