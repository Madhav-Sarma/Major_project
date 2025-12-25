import torch
import torch.nn as nn
import torch.nn.functional as F


class DoubleConv(nn.Module):
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, x):
        return self.net(x)


class Down(nn.Module):
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.net = nn.Sequential(
            nn.MaxPool2d(2),
            DoubleConv(in_channels, out_channels),
        )

    def forward(self, x):
        return self.net(x)


class Up(nn.Module):
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.up = nn.ConvTranspose2d(in_channels, in_channels // 2, kernel_size=2, stride=2)
        self.conv = DoubleConv(in_channels, out_channels)

    def forward(self, x1, x2):
        x1 = self.up(x1)
        # pad if needed
        diffY = x2.size()[2] - x1.size()[2]
        diffX = x2.size()[3] - x1.size()[3]
        x1 = F.pad(x1, [diffX // 2, diffX - diffX // 2,
                        diffY // 2, diffY - diffY // 2])
        x = torch.cat([x2, x1], dim=1)
        return self.conv(x)


class OutConv(nn.Module):
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.conv = nn.Conv2d(in_channels, out_channels, kernel_size=1)

    def forward(self, x):
        return self.conv(x)


class MultiModalUNet(nn.Module):
    """
    Dual-encoder U-Net that fuses sparse XRF (3 channels: Mg, Al, Si) and optical albedo (1 channel).
    Output: 3 channels abundance map (Mg, Al, Si).
    """
    def __init__(self, xrf_in_channels=3, optical_in_channels=1, base_ch=32, out_channels=3):
        super().__init__()

        # Optical encoder
        self.opt_inc = DoubleConv(optical_in_channels, base_ch)
        self.opt_down1 = Down(base_ch, base_ch * 2)
        self.opt_down2 = Down(base_ch * 2, base_ch * 4)

        # XRF encoder (use slightly smaller capacity to avoid overfitting sparse data)
        self.xrf_inc = DoubleConv(xrf_in_channels, base_ch // 2)
        self.xrf_down1 = Down(base_ch // 2, base_ch)
        self.xrf_down2 = Down(base_ch, base_ch * 2)

        # Bottleneck fusion
        self.bottleneck = DoubleConv(base_ch * 4 + base_ch * 2, base_ch * 8)

        # Decoder (use fused skip connections: concat optical + xrf at each scale)
        # up1 takes bottleneck (base_ch*8) and skip (opt_down2 + xrf_down2 outputs)
        self.up1 = Up(base_ch * 8, base_ch * 4)
        # up2 takes output of up1 and skip (opt_down1 + xrf_down1 outputs)
        self.up2 = Up(base_ch * 4, base_ch * 2)
        # up3 takes output of up2 and skip (opt_inc + xrf_inc outputs)
        self.up3 = Up(base_ch * 2, base_ch)

        self.outc = OutConv(base_ch, out_channels)

    def forward(self, xrf, optical):
        # Optical stream
        o1 = self.opt_inc(optical)          # base_ch
        o2 = self.opt_down1(o1)             # base_ch*2
        o3 = self.opt_down2(o2)             # base_ch*4

        # XRF stream
        x1 = self.xrf_inc(xrf)              # base_ch//2
        x2 = self.xrf_down1(x1)             # base_ch
        x3 = self.xrf_down2(x2)             # base_ch*2

        # Fuse at bottleneck
        fused = torch.cat([o3, x3], dim=1)
        b = self.bottleneck(fused)          # base_ch*8

        # Fused skips at each level (concat optical + xrf features of same scale)
        s3 = torch.cat([o3, x3], dim=1)     # scale 3
        s2 = torch.cat([o2, x2], dim=1)     # scale 2
        s1 = torch.cat([o1, x1], dim=1)     # scale 1

        # Decoder
        d1 = self.up1(b, s3)                # base_ch*4
        d2 = self.up2(d1, s2)               # base_ch*2
        d3 = self.up3(d2, s1)               # base_ch

        out = self.outc(d3)                 # 3 channels
        return out


if __name__ == "__main__":
    # quick sanity check
    model = MultiModalUNet()
    xrf = torch.randn(1, 3, 128, 128)      # sparse 25km grid upsampled to patch size
    optical = torch.randn(1, 1, 128, 128)  # 100m albedo patch
    y = model(xrf, optical)
    print("Output shape:", y.shape)
