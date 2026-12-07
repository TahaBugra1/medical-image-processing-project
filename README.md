# BUS-BRA: Meme Ultrasonunda Lezyon Segmentasyonu ve Benign/Malign Sınıflandırma

Medikal Görüntü İşleme dersi projesi. Veri seti: [BUS-BRA (Zenodo)](https://zenodo.org/records/8231412), CC BY 4.0.

- Yol haritası ve deney protokolü: [PLAN.md](PLAN.md)
- Proje kuralları: [CLAUDE.md](CLAUDE.md)

## Kurulum

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
pip install -e .
```

## Veri

BUS-BRA'yı Zenodo'dan indirip `data/raw/BUSBRA/` altına açın. Ham veri git'e eklenmez.

## Atıf

W. Gómez-Flores, M. J. Gregorio-Calas, W. C. de Albuquerque Pereira, "BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems," *Medical Physics*, 2024.

> Bu proje araştırma/eğitim amaçlıdır; klinik tanı aracı değildir.
