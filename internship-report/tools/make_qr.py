"""Make a QR code PNG for a URL, and check that it decodes back to the same URL.

Usage:
    python3 make_qr.py <url> <out.png> [--color 000000] [--scale 20]

Needs segno (pip install segno). The check also needs zxing-cpp and Pillow
(pip install zxing-cpp pillow); without them the check is skipped.

Error correction is level Q, which survives about 25% damage, so a printed or
slightly smudged code still scans. The code has the standard quiet zone of
four modules on every side.
"""
import argparse

import segno


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('url')
    ap.add_argument('out')
    ap.add_argument('--color', default='000000', help='hex colour of the dark modules, no #')
    ap.add_argument('--scale', type=int, default=20, help='pixels per module')
    a = ap.parse_args()

    qr = segno.make(a.url, error='q', micro=False)
    qr.save(a.out, scale=a.scale, border=4, dark='#' + a.color, light='#ffffff')
    side = qr.symbol_size(scale=a.scale, border=4)[0]
    print(f'{a.out}: QR version {qr.version}, error level {qr.error}, {side} x {side} px')

    try:
        import zxingcpp
        from PIL import Image
    except ImportError:
        print('zxing-cpp or Pillow not installed: decode check skipped')
        return
    found = [r.text for r in zxingcpp.read_barcodes(Image.open(a.out))]
    if found != [a.url]:
        raise SystemExit(f'decode check FAILED: read {found!r}')
    print('decode check passed: the code reads back as the URL')


if __name__ == '__main__':
    main()
