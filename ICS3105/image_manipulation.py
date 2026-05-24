from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import math


# LAB 2 - Image Representation and File Size

def lab2_inspect_images():
    
    images = [
        ("photo.png",      "Photograph"),
        ("screenshot.png", "Screenshot"),
        ("logo.jpg",       "Logo"),
    ]

    for filename, label in images:
        path = Path(filename)
        img = Image.open(path)

        width, height = img.size
        channels = len(img.getbands())
        compressed_size = path.stat().st_size

        uncompressed_size = width * height * channels
        ratio = round(uncompressed_size / compressed_size, 2)

        print(f"\n{'='*50}")
        print(f"Image        : {label}")
        print(f"Format       : {img.format} | Mode: {img.mode}")
        print(f"Dimensions   : {width} x {height} pixels")
        print(f"Channels     : {channels}")
        print(f"Compressed   : {compressed_size:,} bytes  ({compressed_size/1024:.1f} KB)")
        print(f"Uncompressed : {uncompressed_size:,} bytes  ({uncompressed_size/1024/1024:.2f} MB)")
        print(f"Ratio        : {ratio}:1")


def lab2_manual_calculations():
    print("\nManual size calculations using S = (W x H x C x b) / 8\n")

    specs = [
        ("1024 x 768  Grayscale  8 bpp",  1024, 768,  1, 8),
        ("1920 x 1080 RGB        8 bpc",  1920, 1080, 3, 8),
        ("3840 x 2160 RGBA       8 bpc",  3840, 2160, 4, 8),
        ("4000 x 3000 RGB       16 bpc",  4000, 3000, 3, 16),
    ]

    for label, W, H, C, b in specs:
        size_bytes = (W * H * C * b) // 8
        size_mb = size_bytes / 1024 / 1024
        print(f"  {label}")
        print(f"    = ({W} x {H} x {C} x {b}) / 8 = {size_bytes:,} bytes  ({size_mb:.2f} MB)\n")

# LAB 4 - Colour Models, Alpha and Transparency

def lab4_alpha_compositing():
    Cf = (255, 0, 0)
    Cb = (0, 0, 255)

    print("Alpha compositing formula: Co = alpha * Cf + (1 - alpha) * Cb")
    print(f"Foreground Cf = {Cf}  (red)")
    print(f"Background Cb = {Cb}  (blue)\n")

    for alpha in [0.25, 0.5, 0.75]:
        Co = tuple(round(alpha * f + (1 - alpha) * b) for f, b in zip(Cf, Cb))
        print(f"  alpha = {alpha}:")
        print(f"    R = {alpha} x {Cf[0]} + {1-alpha} x {Cb[0]} = {Co[0]}")
        print(f"    G = {alpha} x {Cf[1]} + {1-alpha} x {Cb[1]} = {Co[1]}")
        print(f"    B = {alpha} x {Cf[2]} + {1-alpha} x {Cb[2]} = {Co[2]}")
        print(f"    Output Co = {Co}\n")


def lab4_python_composite():
    W, H = 400, 250

    background = Image.new("RGB", (W, H), (30, 65, 120))
    foreground = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    draw = ImageDraw.Draw(foreground)
    draw.rectangle((80, 50, 320, 200), fill=(255, 80, 40, 128))

    combined = Image.alpha_composite(background.convert("RGBA"), foreground)
    combined.save("alpha_composite.png")
    print("Saved: alpha_composite.png")


def lab4_alpha_comparison_figure():
    W, H = 400, 250
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))

    alpha_values = [(64, "alpha = 0.25"), (128, "alpha = 0.50"), (191, "alpha = 0.75")]

    for ax, (alpha_val, label) in zip(axes, alpha_values):
        bg   = Image.new("RGB",  (W, H), (30, 65, 120))
        fg   = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(fg)
        draw.rectangle((80, 50, 320, 200), fill=(255, 80, 40, alpha_val))
        comp = Image.alpha_composite(bg.convert("RGBA"), fg).convert("RGB")
        ax.imshow(comp)
        ax.set_title(label, fontweight='bold')
        ax.axis('off')

    plt.suptitle("Lab 4 - Alpha Compositing at Different Opacity Values", fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig("lab4_alpha_comparison.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: lab4_alpha_comparison.png")


def lab4_rgb_to_cmy():
    # Simple CMY conversion using C = 1-R, M = 1-G, Y = 1-B
    R, G, B = 0.2, 0.5, 0.9

    C = round(1 - R, 1)
    M = round(1 - G, 1)
    Y = round(1 - B, 1)

    print(f"RGB to CMY conversion for ({R}, {G}, {B}):")
    print(f"  C = 1 - {R} = {C}")
    print(f"  M = 1 - {G} = {M}")
    print(f"  Y = 1 - {B} = {Y}")
    print(f"  CMY = ({C}, {M}, {Y})")

# LAB 6 - Editing, Resampling, Histograms and Filters

def lab6_resampling():
    img = Image.open("photo.png").convert("RGB")
    w, h = img.size
    print(f"Original size: {w} x {h}")

    small = img.resize((w // 4, h // 4), Image.Resampling.BICUBIC)
    print(f"Downscaled to: {small.size[0]} x {small.size[1]}")

    methods = {
        "nearest":  Image.Resampling.NEAREST,
        "bilinear": Image.Resampling.BILINEAR,
        "bicubic":  Image.Resampling.BICUBIC,
    }

    upscaled = {}
    for name, method in methods.items():
        up = small.resize((w, h), method)
        up.save(f"resized_{name}.jpg", quality=95)
        upscaled[name] = up
        print(f"Saved: resized_{name}.jpg")

    cx, cy = w // 2, h // 2
    crop_box = (cx - 150, cy - 150, cx + 150, cy + 150)

    fig, axes = plt.subplots(1, 4, figsize=(16, 4))
    titles = ["Original", "Nearest-Neighbour", "Bilinear", "Bicubic"]
    all_images = [img] + [upscaled[n] for n in methods]

    for ax, im, title in zip(axes, all_images, titles):
        ax.imshow(im.crop(crop_box))
        ax.set_title(title, fontsize=11, fontweight='bold')
        ax.axis('off')

    plt.suptitle("Lab 6A - Resampling Comparison (Centre Crop)", fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig("lab6_resampling_comparison.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: lab6_resampling_comparison.png")


def lab6_histogram():
    img = Image.open("photo.png").convert("L")
    arr = np.asarray(img).astype(np.float32)

    imin, imax = arr.min(), arr.max()
    print(f"Original intensity range: {int(imin)} to {int(imax)}")

    stretched = np.clip((arr - imin) / (imax - imin) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(stretched).save("contrast_stretched.png")

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].imshow(arr, cmap='gray', vmin=0, vmax=255)
    axes[0, 0].set_title("Original Grayscale", fontweight='bold')
    axes[0, 0].axis('off')

    axes[0, 1].imshow(stretched, cmap='gray', vmin=0, vmax=255)
    axes[0, 1].set_title("Contrast Stretched", fontweight='bold')
    axes[0, 1].axis('off')

    axes[1, 0].hist(arr.ravel(), bins=256, color='steelblue', edgecolor='none')
    axes[1, 0].set_title("Original Histogram")
    axes[1, 0].set_xlabel("Intensity (0-255)")
    axes[1, 0].set_ylabel("Pixel Count")
    axes[1, 0].set_xlim(0, 255)

    axes[1, 1].hist(stretched.ravel(), bins=256, color='darkorange', edgecolor='none')
    axes[1, 1].set_title("Stretched Histogram")
    axes[1, 1].set_xlabel("Intensity (0-255)")
    axes[1, 1].set_ylabel("Pixel Count")
    axes[1, 1].set_xlim(0, 255)

    plt.suptitle("Lab 6B - Histogram and Contrast Stretching", fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig("lab6_histogram.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: lab6_histogram.png")
    print("Saved: contrast_stretched.png")


def lab6_blur_sharpen():
    img = Image.open("photo.png").convert("RGB")
    w, h = img.size

    blurred   = img.filter(ImageFilter.GaussianBlur(radius=2))
    sharpened = img.filter(ImageFilter.SHARPEN)

    blurred.save("blurred.jpg",    quality=95)
    sharpened.save("sharpened.jpg", quality=95)

    cx, cy = w // 2, h // 2
    crop_box = (cx - 200, cy - 200, cx + 200, cy + 200)

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    panels = [(img, "Original"), (blurred, "Gaussian Blur (radius=2)"), (sharpened, "Sharpened")]

    for ax, (im, title) in zip(axes, panels):
        ax.imshow(im.crop(crop_box))
        ax.set_title(title, fontweight='bold')
        ax.axis('off')

    plt.suptitle("Lab 6C - Blur and Sharpen Filters (Centre Crop)", fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig("lab6_blur_sharpen.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: blurred.jpg")
    print("Saved: sharpened.jpg")
    print("Saved: lab6_blur_sharpen.png")


# LAB 7 - Image Quality, Accessibility and Web Delivery

def lab7_mse_psnr():
    orig = Image.open("photo.png").convert("RGB")
    orig.save("photo_original.png")
    A = np.asarray(orig).astype(np.float32)
    w, h = orig.size

    results = []
    for quality in [75, 20]:
        fname = f"photo_jpeg{quality}.jpg"
        orig.save(fname, quality=quality)

        comp = Image.open(fname).convert("RGB").resize(orig.size)
        B    = np.asarray(comp).astype(np.float32)

        mse  = np.mean((A - B) ** 2)

        psnr = 10 * math.log10((255 ** 2) / mse) if mse > 0 else float("inf")

        size = Path(fname).stat().st_size
        results.append((quality, round(mse, 4), round(psnr, 2), size))
        print(f"  JPEG q={quality}: MSE = {mse:.4f},  PSNR = {psnr:.2f} dB,  Size = {size/1024:.1f} KB")

    crop_box = (w // 4, h // 4, 3 * w // 4, 3 * h // 4)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    captions = [
        "Original (PNG)",
        f"JPEG q=75\nMSE = {results[0][1]},  PSNR = {results[0][2]} dB",
        f"JPEG q=20\nMSE = {results[1][1]},  PSNR = {results[1][2]} dB",
    ]
    images = [orig, Image.open("photo_jpeg75.jpg"), Image.open("photo_jpeg20.jpg")]

    for ax, im, cap in zip(axes, images, captions):
        ax.imshow(im.crop(crop_box))
        ax.set_title(cap, fontweight='bold', fontsize=10)
        ax.axis('off')

    plt.suptitle("Lab 7A - MSE and PSNR: Original vs Compressed", fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig("lab7_psnr_comparison.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved: lab7_psnr_comparison.png")


if __name__ == "__main__":

    print("\n===== LAB 2: Image Representation and File Size =====")
    lab2_inspect_images()
    lab2_manual_calculations()

    print("\n===== LAB 4: Colour Models, Alpha and Transparency =====")
    lab4_alpha_compositing()
    lab4_python_composite()
    lab4_alpha_comparison_figure()
    lab4_rgb_to_cmy()

    print("\n===== LAB 6: Editing, Resampling, Histograms and Filters =====")
    lab6_resampling()
    lab6_histogram()
    lab6_blur_sharpen()

    print("\n===== LAB 7: Image Quality, Accessibility and Web Delivery =====")
    lab7_mse_psnr()

    print("\nDone. All output images are saved in this folder.")
