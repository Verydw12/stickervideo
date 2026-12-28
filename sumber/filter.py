"""Filter tipis "bersih hangat": dipakai di video dan diekspor jadi LUT .cube."""
import os, numpy as np

def grade(x):
    """x: array RGB 0..1"""
    x = np.power(np.clip(x, 0, 1), 0.97)                      # sedikit lebih terang
    x = x + 0.16 * (x - 0.5) * x * (1 - x) * 4                # kontras lembut
    luma = (x * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    x = luma + (x - luma) * 1.07                              # warna sedikit lebih hidup
    mid = 4 * luma * (1 - luma)
    x = x + mid * np.array([0.016, 0.004, -0.018])            # hangat tipis
    x = x - 0.05 * np.clip(x - 0.7, 0, None) / 0.3             # putih diredam
    return np.clip(x * 0.985 + 0.012, 0, 1)                   # hitam tidak pekat

if __name__ == '__main__':
    n = 33
    v = np.linspace(0, 1, n)
    b, g, r = np.meshgrid(v, v, v, indexing='ij')             # merah berubah paling cepat
    out = grade(np.stack([r, g, b], -1)).reshape(-1, 3)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'filter', 'bersih-hangat.cube')
    with open(path, 'w') as f:
        f.write('TITLE "bersih-hangat"\nLUT_3D_SIZE %d\n' % n)
        f.writelines('%.6f %.6f %.6f\n' % tuple(p) for p in out)
