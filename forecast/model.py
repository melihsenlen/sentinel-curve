import torch
import torch.nn as nn


class SentinelCurve(nn.Module):
    def __init__(self, inputs: int = 2, hidden: int = 64, layers: int = 2):
        super().__init__()

        self.lstm    = nn.LSTM(inputs, hidden, layers, batch_first=True)
        self.fc      = nn.Linear(hidden, inputs) # output size is same as input size (cpu, memory)
        self.dropout = nn.Dropout(0.1) # seasoning...

    def forward(self, out: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(out)
        out = out[:, -1, :]
        out = self.dropout(out)
        out = self.fc(out)
        return out