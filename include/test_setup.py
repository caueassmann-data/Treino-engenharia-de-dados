import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import sys

def test_setup():
    print(f"Versão do Python: {sys.version}")
    
    # Teste Numpy
    arr = np.array([1, 2, 3, 4, 5])
    print(f"Numpy: Array criado com sucesso. Média: {arr.mean()}")
    
    # Teste Pandas
    df = pd.DataFrame({'A': [1, 2], 'B': [3, 4]})
    print("Pandas: DataFrame criado com sucesso:")
    print(df)
    
    # Teste Scikit-Learn
    X = np.array([[1, 1], [1, 2], [2, 2], [2, 3]])
    y = np.dot(X, np.array([1, 2])) + 3
    model = LinearRegression().fit(X, y)
    print(f"Scikit-Learn: Modelo treinado. Score: {model.score(X, y)}")
    
    print("\nAmbiente configurado corretamente!")

if __name__ == "__main__":
    test_setup()
