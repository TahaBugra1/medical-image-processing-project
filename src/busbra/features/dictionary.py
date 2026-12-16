"""Name, group and formula of every handcrafted feature column."""

from __future__ import annotations

import re

import pandas as pd

GLCM_FORMULAS = {
    "contrast": "Σ P(i,j)·(i−j)²",
    "correlation": "Σ P(i,j)·(i−μi)(j−μj) / (σi·σj)",
    "energy": "√ASM",
    "homogeneity": "Σ P(i,j) / (1+(i−j)²)",
    "dissimilarity": "Σ P(i,j)·|i−j|",
    "asm": "Σ P(i,j)²",
}

FIXED = {
    "shape_area_px": ("shape", "Lezyon alanı A = Σ M (piksel)"),
    "shape_perimeter_px": ("shape", "Kontur çevresi P (skimage perimeter)"),
    "shape_solidity": ("shape", "A / A_dışbükey_zarf"),
    "shape_circularity": ("shape", "4πA / P²"),
    "shape_depth_width_ratio": ("shape", "Sınırlayıcı kutu yüksekliği / genişliği"),
    "shape_eccentricity": ("shape", "Eşdeğer elipsin dışmerkezliği √(1 − b²/a²)"),
    "shape_perimeter_to_convex_perimeter": ("shape", "P / P_dışbükey_zarf"),
    "shape_extent": ("shape", "A / A_sınırlayıcı_kutu"),
    "shape_orientation_deg": ("shape", "Büyük eksen ile dikey eksen arası açı |θ| (0 = dikine, 90 = yatay)"),
    "shape_radial_mean": ("shape", "r̄; r_i = ‖c_i − c̄‖ / max r, eşit aralıklı kontur noktaları"),
    "shape_radial_std": ("shape", "σ(r_i)"),
    "shape_radial_entropy_bits": ("shape", "−Σ p_k log₂ p_k, r_i histogramı"),
    "shape_radial_area_ratio": ("shape", "Σ_{r_i>r̄} (r_i − r̄) / (N·r̄)"),
    "shape_radial_roughness": ("shape", "ortalama |r_i − r_{i+1}|"),
    "intensity_mean": ("intensity", "Lezyon içi ortalama I/255"),
    "intensity_std": ("intensity", "Lezyon içi standart sapma"),
    "intensity_skewness": ("intensity", "E[z³], z = (I − μ)/σ"),
    "intensity_excess_kurtosis": ("intensity", "E[z⁴] − 3"),
    "intensity_entropy_bits": ("intensity", "−Σ p_k log₂ p_k, 256 seviyeli histogram"),
    "ring_mean": ("ring", "Halka içi ortalama I/255; halka R = {0 < D(x) ≤ w}, w = round(oran·√(A/π))"),
    "ring_std": ("ring", "Halka içi standart sapma"),
    "ring_entropy_bits": ("ring", "−Σ p_k log₂ p_k, halka histogramı"),
    "ring_lesion_contrast": ("ring", "(μ_halka − μ_lezyon) / (μ_halka + μ_lezyon)"),
    "posterior_lateral_ratio": ("acoustic", "Lezyon altı bölge ortalaması / yan-arka bölgeler ortalaması"),
    "ring_minus_lesion_mean": ("acoustic", "Sabit genişlikli dış bant ortalaması − lezyon ortalaması"),
    "boundary_gradient_mean": ("acoustic", "Lezyon kenar piksellerinde Sobel gradyan büyüklüğü ortalaması"),
}

PATTERNS = [
    (r"intensity_p(\d+)", "intensity", "Lezyon içi I/255'in {0}. yüzdeliği"),
    (r"ring_p(\d+)", "ring", "Halka içi I/255'in {0}. yüzdeliği"),
    (r"shape_fourier_(\d+)", "shape", "(|Z_{0}| + |Z_−{0}|) / max(|Z_1|, |Z_−1|), Z = FFT(x + iy)"),
    (r"glcm_d(\d+)_a(\d+)_(\w+)", "glcm", "Lezyon içi simetrik GLCM, mesafe {0}, açı {1}°: {2}"),
    (r"ring_glcm_d(\d+)_a(\d+)_(\w+)", "ring", "Halka içi simetrik GLCM, mesafe {0}, açı {1}°: {2}"),
    (r"lbp_p(\d+)_r(\d+)_bin(\d+)", "lbp", "Uniform LBP ({0} komşu, yarıçap {1}) histogramında {2}. kutunun oranı"),
]


def describe(name: str) -> tuple[str, str]:
    if name in FIXED:
        return FIXED[name]
    for pattern, group, template in PATTERNS:
        match = re.fullmatch(pattern, name)
        if match:
            parts = [GLCM_FORMULAS.get(part, part) for part in match.groups()]
            return group, template.format(*parts)
    raise KeyError(f"No dictionary entry for feature {name!r}.")


def feature_dictionary(names: list[str]) -> pd.DataFrame:
    rows = [(name, *describe(name)) for name in names]
    return pd.DataFrame(rows, columns=["feature", "group", "formula"])
