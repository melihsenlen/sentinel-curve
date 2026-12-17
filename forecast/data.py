import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler


class DataReader: 
    def __init__(self, data: dict):
        self.path   = data["path"]
        self.window = data["window"]
        self.scaler = MinMaxScaler()

    def read(self) -> np.ndarray:
        df = pd.read_csv(self.path)
        df = df[["cpu", "memory"]]
        scaled = self.scaler.fit_transform(df)
        return scaled

    def sequences(self) -> tuple[np.ndarray, np.ndarray]:
        data = self.read()
        X, y = [], []

        for i in range(len(data) - self.window):
            X.append(data[i:i+self.window])
            y.append(data[i+self.window])

        X = np.array(X, dtype=np.float32)
        y = np.array(y, dtype=np.float32)
        return X, y

    def inverse(self, data):
        return self.scaler.inverse_transform(data)