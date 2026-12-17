import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, TensorDataset


class Curve:
    def __init__(self, config, reader, model):
        self.config = config
        self.reader = reader
        self.X, self.y = self.reader.sequences()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model  = model.to(self.device)

        print(f"Reading: {self.config.inputs()}")

    def train(self):
        dataloader = DataLoader(
            TensorDataset(torch.from_numpy(self.X), torch.from_numpy(self.y)), # dataset
            self.config.training["batch"], # batch_size
            True # shuffle
        )

        epochs     = self.config.training["epochs"]
        criterion  = torch.nn.MSELoss()
        optimizer  = torch.optim.Adam(self.model.parameters(), lr=self.config.training["lr"])

        self.model.train()
        for epoch in range(epochs):
            total = 0

            for Xb, yb in dataloader:
                Xb, yb = Xb.to(self.device), yb.to(self.device)
                loss = criterion(self.model(Xb), yb)
                loss.backward()
                optimizer.step()
                optimizer.zero_grad()
                total += loss.item() * Xb.size(0)

            print(f"Epoch {epoch + 1:>2}/{epochs} | Loss: {total / len(dataloader.dataset):8.6f}")

    def predict(self) -> np.ndarray:
        future = (self.config.inference["future"] + self.config.data["window"])
        noise  = self.config.inference["noise"]

        self.model.eval()
        predictions = []

        with torch.no_grad():
            fitted = self.model(torch.from_numpy(self.X).float().to(self.device)).cpu().numpy()
            predictions.extend(fitted)

            sequence = self.X[-1].copy()
            for _ in range(future):
                tensor = torch.from_numpy(sequence[np.newaxis]).float().to(self.device)
                step = self.model(tensor).cpu().numpy()[0]
                step += np.random.normal(scale=noise, size=step.shape) # noise
                predictions.append(step)
                sequence = np.vstack([sequence[1:], step])

        return self.reader.inverse(np.array(predictions))

    def save(self, predictions: np.ndarray):
        df = pd.DataFrame(predictions, columns=["cpu", "memory"])
        df.insert(0, "timestep", range(len(df)))

        historical     = len(predictions) - self.config.inference["future"]
        df["forecast"] = df["timestep"] >= historical

        output = self.config.predictions()
        output.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output, index=False)

        print(f"Predictions saved: {output}")
