"""
GridFlowX Solar Forecasting LSTM Model
======================================
Production-grade Residual LSTM for Solar Power Trajectory Forecasting.
Matches authoritative reference implementation in solar.ipynb (Cell 8).
"""

import torch
import torch.nn as nn


class GridFlowXSolarLSTM(nn.Module):
    """
    Production-grade Residual LSTM for Solar Power Trajectory Forecasting.
    Includes Layer Normalization and Residual Feedforward Projection.
    """

    def __init__(
        self,
        input_dim: int = 10,
        hidden_dim: int = 64,
        num_layers: int = 2,
        output_dim: int = 4,
        dropout: float = 0.1,
    ):
        super(GridFlowXSolarLSTM, self).__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.output_dim = output_dim

        # 1. Recurrent Feature Extraction
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )

        # 2. Recurrent Output Normalization
        self.layer_norm = nn.LayerNorm(hidden_dim)

        # 3. Non-Linear Projection Head with Residual Connection
        self.fc1 = nn.Linear(hidden_dim, 48)
        self.relu = nn.GELU()
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(48, output_dim)

        # Linear residual bypass from hidden state to output
        self.residual_proj = nn.Linear(hidden_dim, output_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x shape: [batch_size, 96, input_dim]
        lstm_out, (h_n, _) = self.lstm(x)

        # Last time-step hidden representation
        last_hidden = self.layer_norm(h_n[-1])

        # Residual projection
        dense_out = self.fc2(self.dropout(self.relu(self.fc1(last_hidden))))
        residual = self.residual_proj(last_hidden)

        return dense_out + residual


# Alias for compatibility with documentation
SolarLSTMForecaster = GridFlowXSolarLSTM
