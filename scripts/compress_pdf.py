#!/usr/bin/env python3
"""Kompres PDF (terutama hasil scan) agar di bawah batas ukuran tertentu.

Berguna untuk upload dokumen yang dibatasi ukurannya (mis. syarat .co.id < 2MB).
Mengubah tiap halaman jadi grayscale JPEG beresolusi secukupnya — tetap terbaca,
ukuran jauh lebih kecil. File asli tidak diubah (hasil ditulis ke file baru).

Butuh: pymupdf, Pillow
    pip install pymupdf Pillow

Pakai:
    python scripts/compress_pdf.py "input.pdf"
    python scripts/compress_pdf.py "input.pdf" -o "output.pdf" --max-mb 2
"""
import argparse
import io
import sys

try:
    import pymupdf
    from PIL import Image
except ImportError:
    sys.exit("Butuh dependency: pip install pymupdf Pillow")


# (lebar target px, kualitas JPEG) — dicoba dari kualitas terbaik ke terkecil
STEPS = [(1300, 60), (1200, 55), (1100, 50), (1000, 45), (900, 40), (800, 40), (750, 35)]


def _render(src_path, target_w, quality):
    src = pymupdf.open(src_path)
    out = pymupdf.open()
    for page in src:
        zoom = target_w / page.rect.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom),
                              colorspace=pymupdf.csGRAY)
        img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True)
        p = out.new_page(width=pix.width, height=pix.height)
        p.insert_image(pymupdf.Rect(0, 0, pix.width, pix.height), stream=buf.getvalue())
    return out.tobytes(garbage=4, deflate=True)


def compress(src_path, out_path, max_bytes):
    for w, q in STEPS:
        data = _render(src_path, w, q)
        print(f"  width={w}px q={q}: {len(data)//1024} KB")
        if len(data) < max_bytes:
            with open(out_path, "wb") as f:
                f.write(data)
            print(f"\nOK -> {out_path}  ({len(data)//1024} KB)")
            return True
    print("Masih di atas batas pada pengaturan terendah.")
    return False


def main():
    ap = argparse.ArgumentParser(description="Kompres PDF ke bawah batas ukuran.")
    ap.add_argument("src", help="file PDF sumber")
    ap.add_argument("-o", "--out", help="file keluaran (default: <src>_compressed.pdf)")
    ap.add_argument("--max-mb", type=float, default=2.0, help="batas ukuran MB (default 2)")
    args = ap.parse_args()

    out = args.out or args.src.rsplit(".", 1)[0] + "_compressed.pdf"
    # target sedikit di bawah batas biar aman
    max_bytes = int(args.max_mb * 0.95 * 1024 * 1024)
    print(f"Kompres: {args.src} (target < {args.max_mb} MB)")
    ok = compress(args.src, out, max_bytes)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
