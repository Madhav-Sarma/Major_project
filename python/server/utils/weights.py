import torch
import torch.nn as nn


class WeightedMSELoss(nn.Module):
    """Weighted MSE to prioritize high-confidence solar flare data.
    weights: same shape as target (H, W) or (N, 1, H, W) broadcastable.
    """
    def __init__(self, reduction: str = "mean"):
        super().__init__()
        assert reduction in ("mean", "sum"), "reduction must be 'mean' or 'sum'"
        self.reduction = reduction

    def forward(self, input: torch.Tensor, target: torch.Tensor, weights: torch.Tensor):
        # Ensure weights broadcast to input/target shape
        if weights.dim() == 2:
            weights = weights.unsqueeze(0).unsqueeze(0)  # (1,1,H,W)
        elif weights.dim() == 3:
            weights = weights.unsqueeze(1)  # (N,1,H,W)
        # Broadcast to number of channels
        if weights.size(1) == 1 and input.size(1) > 1:
            weights = weights.expand(-1, input.size(1), -1, -1)
        loss = (weights * (input - target) ** 2)
        if self.reduction == "mean":
            return loss.mean()
        return loss.sum()
