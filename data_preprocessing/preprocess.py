# -*- coding: utf-8 -*-
"""Beyin MR veri ön işleme — Umut Ulaş Sayın.
Ham kaynakları değiştirmez. Yeni bir proje çıktı dizininde çalışır.
Kaynaklar: Figshare 1512427 v5; BraTS 2020 (awsaf49/brats20-dataset-training-validation);
Gazi Brains 2020 v2 (gazibrains2020/gazi-brains-2020).
Kurulum: pip install numpy pandas h5py opencv-python-headless nibabel scikit-learn matplotlib tqdm
Kullanım: python preprocess.py --help
"""
import argparse
import hashlib
from pathlib import Path
import os
import cv2
import h5py
import nibabel as nib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from sklearn.model_selection import train_test_split
from tqdm.auto import tqdm


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figshare", type=Path, required=True, help="Çıkarılmış MAT_Files klasörü")
    parser.add_argument("--brats", type=Path, required=True, help="Ham BraTS kök klasörü")
    parser.add_argument("--gazi", type=Path, required=True, help="Gazi kök klasörü (data içerir)")
    parser.add_argument("--output", type=Path, required=True, help="Yeni proje çıktı dizini")
    parser.add_argument("--confirm-gazi-labels", action="store_true", help="Kaynak belgesinden 51–100 sağlıklı etiketlerini doğruladığınızı belirtir")
    args = parser.parse_args()
    if not args.confirm_gazi_labels:
        parser.error("Gazi hasta etiketlerini kaynak belgesinden doğrulayın; ardından --confirm-gazi-labels kullanın.")
    for path in (args.figshare, args.brats, args.gazi):
        if not path.is_dir():
            parser.error(f"Kaynak bulunamadı: {path}")
    BASE_DIR = str(args.output.resolve())
    root = Path(BASE_DIR) / "data_preprocessing"
    for name in ("processed", "reports"):
        p = root / name
        if p.exists() and any(p.iterdir()):
            parser.error(f"Mevcut çıktıları korumak için yeni dizin seçin: {p}")
    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    mat_files = sorted(args.figshare.rglob("*.mat"))
    seg_files = sorted(args.brats.rglob("*_seg.nii*"))
    if not mat_files or not seg_files:
        parser.error("MAT veya BraTS maske dosyaları bulunamadı.")
    class_names = {
        1: "Meningioma",
        2: "Glioma",
        3: "Pituitary"
    }
    records = []
    errors = []
    seen_hashes = set()

    for file in tqdm(mat_files, desc="MR görüntüleri inceleniyor"):
        try:
            with h5py.File(file, "r") as f:
                data = f["cjdata"]

                img = np.array(data["image"]).T
                label = int(np.array(data["label"]).item())

                pid = "".join(
                    chr(int(c))
                    for c in np.array(data["PID"]).flatten()
                ).strip()

                # Bozuk veya boş görüntü kontrolü
                if (img.ndim != 2 or img.size == 0
                    or not np.isfinite(img).all()
                    or img.min() == img.max()
                    or not pid or label not in class_names):
                    errors.append([str(file), "Gecersiz veri"])
                    continue

                # Birebir tekrar kontrolü
                img_hash = hashlib.sha256(
                    str(img.shape).encode() +
                    img.astype(np.float32).tobytes()
                ).hexdigest()

                duplicate = img_hash in seen_hashes
                seen_hashes.add(img_hash)

                records.append({
                    "file": str(file),
                    "patient_id": pid,
                    "label": label,
                    "class_name": class_names[label],
                    "height": img.shape[0],
                    "width": img.shape[1],
                    "image_hash": img_hash,
                    "duplicate": duplicate
                })

        except Exception as e:
            errors.append([str(file), str(e)])

    df = pd.DataFrame(records)
    error_df = pd.DataFrame(errors, columns=["file", "reason"])

    print("\n--- VERİ TEMİZLEME ÖZETİ ---")
    print("Ham görüntü sayısı:", len(mat_files))
    print("Bozuk/geçersiz görüntü:", len(errors))
    print("Tekrarlı görüntü:", df["duplicate"].sum())
    print("Hasta sayısı:", df["patient_id"].nunique())

    print("\nSınıf dağılımı:")
    print(df["class_name"].value_counts())


    clean_df = df[~df["duplicate"]].copy()

    # Her hastanın tek bir tümör sınıfına sahip olduğunu doğrula
    assert clean_df.groupby("patient_id")["label"].nunique().max() == 1

    patients = clean_df[
        ["patient_id", "label"]
    ].drop_duplicates()

    # Hasta bazlı %70 eğitim, %30 geçici ayrım
    train_patients, temp_patients = train_test_split(
        patients,
        test_size=0.30,
        random_state=42,
        stratify=patients["label"]
    )

    # Kalan hastaları doğrulama ve test olarak ayır
    val_patients, test_patients = train_test_split(
        temp_patients,
        test_size=0.50,
        random_state=42,
        stratify=temp_patients["label"]
    )

    train_ids = set(train_patients["patient_id"])
    val_ids = set(val_patients["patient_id"])
    test_ids = set(test_patients["patient_id"])

    # Veri sızıntısı kontrolü
    assert not train_ids & val_ids
    assert not train_ids & test_ids
    assert not val_ids & test_ids

    split_map = {
        **{pid: "train" for pid in train_ids},
        **{pid: "val" for pid in val_ids},
        **{pid: "test" for pid in test_ids}
    }

    clean_df["split"] = clean_df["patient_id"].map(split_map)

    print("Hasta bazlı veri ayrımı tamamlandı!")
    print("Hasta çakışması: 0")

    print("\nHasta sayıları:")
    print(clean_df.groupby("split")["patient_id"].nunique())

    print("\nGörüntü sayıları:")
    print(clean_df["split"].value_counts())

    print("\nSınıf dağılım tablosu:")
    print(pd.crosstab(
        clean_df["class_name"],
        clean_df["split"],
        margins=True
    ))


    processed_dir = Path(BASE_DIR) / "data_preprocessing/processed/Classification"

    for split in ["train", "val", "test"]:
        for class_name in class_names.values():
            (processed_dir / split / class_name).mkdir(
                parents=True, exist_ok=True
            )

    saved_paths = []

    for row in tqdm(
        clean_df.itertuples(index=False),
        total=len(clean_df),
        desc="Görüntüler işleniyor"
    ):
        with h5py.File(row.file, "r") as f:
            img = np.array(f["cjdata"]["image"]).T

        # 256x256 boyutlandırma
        img = cv2.resize(
            img.astype(np.float32),
            (256, 256),
            interpolation=cv2.INTER_AREA
        )

        # Min-Max normalizasyonu
        img = (img - img.min()) / (
            img.max() - img.min() + 1e-8
        )

        # Normalize edilmiş görüntüyü kaydet
        save_path = (
            processed_dir / row.split /
            row.class_name /
            (Path(row.file).stem + ".npy")
        )

        np.save(save_path, img)
        saved_paths.append(str(save_path))

    clean_df["processed_path"] = saved_paths

    print("\nİşlenen görüntü:", len(saved_paths))
    print("Yeni boyut:", img.shape)
    print("Minimum piksel:", img.min())
    print("Maksimum piksel:", img.max())
    print("İşlem tamamlandı!")

    reports_dir = Path(BASE_DIR) / "data_preprocessing/reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    # Kaydedilen görüntülerin tamamını kontrol et
    for path in tqdm(saved_paths, desc="Son kontrol"):
        arr = np.load(path)
        assert arr.shape == (256, 256)
        assert np.isfinite(arr).all()
        assert arr.min() >= 0 and arr.max() <= 1

    assert len(set(saved_paths)) == len(clean_df)

    # Sınıf dağılım tablosu
    distribution = pd.crosstab(
        clean_df["class_name"],
        clean_df["split"],
        margins=True
    )

    distribution = distribution[
        ["train", "val", "test", "All"]
    ]

    distribution.to_csv(
        reports_dir / "figshare_sinif_dagilimi.csv"
    )

    # Hasta bazlı veri ayrımını kaydet
    clean_df.to_csv(
        reports_dir / "figshare_veri_listesi.csv",
        index=False
    )

    # Veri temizleme raporu
    summary = pd.DataFrame({
        "Olcut": [
            "Ham görüntü",
            "Bozuk/geçersiz görüntü",
            "Tekrarlı görüntü",
            "İşlenmiş görüntü",
            "Hasta sayısı",
            "Hasta çakışması"
        ],
        "Deger": [
            len(mat_files),
            len(errors),
            int(df["duplicate"].sum()),
            len(clean_df),
            clean_df["patient_id"].nunique(),
            0
        ]
    })

    summary.to_csv(
        reports_dir / "figshare_temizleme_raporu.csv",
        index=False
    )

    print(distribution)
    print("\nTüm kontroller başarılı!")
    print("Raporlar Google Drive'a kaydedildi.")

    error_df.to_csv(reports_dir / "figshare_hatalar.csv", index=False)
    brats_patients = pd.DataFrame({
        "patient_id": [p.parent.name for p in seg_files],
        "mask_path": [str(p) for p in seg_files]
    })

    assert brats_patients["patient_id"].is_unique

    train_b, temp_b = train_test_split(
        brats_patients,
        test_size=0.30,
        random_state=42
    )

    val_b, test_b = train_test_split(
        temp_b,
        test_size=0.50,
        random_state=42
    )

    brats_df = pd.concat([
        train_b.assign(split="train"),
        val_b.assign(split="val"),
        test_b.assign(split="test")
    ], ignore_index=True)

    # Hasta çakışması kontrolü
    assert brats_df.groupby("patient_id")["split"].nunique().max() == 1

    print("Hasta bazlı ayrım başarılı!")
    print("Hasta çakışması: 0")
    print("\nHasta dağılımı:")
    print(brats_df["split"].value_counts())

    brats_df.to_csv(
        reports_dir / "brats_hasta_ayrimi.csv",
        index=False
    )

    print("\nHasta ayrım listesi kaydedildi.")
    brats_output = root / "processed/BraTS"
    modalities = ["t1", "t1ce", "t2", "flair"]

    brats_records = []
    brats_errors = []

    for row in tqdm(
        brats_df.itertuples(index=False),
        total=len(brats_df),
        desc="BraTS hastaları işleniyor"
    ):
        try:
            mask_path = Path(row.mask_path)
            patient_dir = mask_path.parent

            seg = nib.load(mask_path)
            mask = seg.get_fdata(dtype=np.float32)

            assert np.isfinite(mask).all()
            assert np.isin(mask, [0, 1, 2, 4]).all()

            volumes = []

            for modality in modalities:
                path = next(
                    patient_dir.glob(f"*_{modality}.nii*")
                )

                scan = nib.load(path)
                volume = scan.get_fdata(dtype=np.float32)

                assert volume.shape == mask.shape
                assert np.allclose(scan.affine, seg.affine)
                assert np.isfinite(volume).all()

                volumes.append(volume)

            images = []
            masks = []
            indices = []

            for z in range(mask.shape[2]):
                slices = [v[:, :, z].T for v in volumes]

                # Tamamen boş kesitleri ele
                if not any(np.any(s) for s in slices):
                    if np.any(mask[:, :, z]):
                        raise ValueError("Boş MR, dolu maske")
                    continue

                channels = []

                for img in slices:
                    img = cv2.resize(
                        img, (256, 256),
                        interpolation=cv2.INTER_LINEAR
                    )

                    img = (img - img.min()) / (
                        img.max() - img.min() + 1e-8
                    )

                    channels.append(img)

                image = np.stack(channels, axis=-1)

                # Maske etiketlerini koru
                target = cv2.resize(
                    mask[:, :, z].T,
                    (256, 256),
                    interpolation=cv2.INTER_NEAREST
                ).astype(np.uint8)

                images.append(image.astype(np.float16))
                masks.append(target)
                indices.append(z)

            assert len(images) > 0

            output_dir = brats_output / row.split
            output_dir.mkdir(parents=True, exist_ok=True)

            output_path = output_dir / f"{row.patient_id}.npz"

            np.savez_compressed(
                output_path,
                images=np.stack(images),
                masks=np.stack(masks),
                slice_indices=np.array(indices)
            )

            brats_records.append({
                "patient_id": row.patient_id,
                "split": row.split,
                "raw_slices": mask.shape[2],
                "processed_slices": len(images),
                "removed_slices": mask.shape[2] - len(images),
                "tumor_slices": sum(
                    np.any(m) for m in masks
                )
            })

        except Exception as e:
            brats_errors.append({
                "patient_id": row.patient_id,
                "error": str(e)
            })

    brats_report = pd.DataFrame(brats_records)

    brats_report.to_csv(
        reports_dir / "brats_isleme_raporu.csv",
        index=False
    )

    pd.DataFrame(
        brats_errors,
        columns=["patient_id", "error"]
    ).to_csv(
        reports_dir / "brats_hatalar.csv",
        index=False
    )

    print("\nİşlenen hasta:", len(brats_records))
    print("Hatalı hasta:", len(brats_errors))

    if not brats_report.empty:
        print(brats_report.groupby("split")[
            ["raw_slices", "processed_slices",
             "removed_slices", "tumor_slices"]
        ].sum())

    print("\nBraTS ön işleme döngüsü tamamlandı!")

    if brats_errors:
        raise RuntimeError("BraTS hasta hataları var; brats_hatalar.csv dosyasını inceleyin.")
    destination = brats_output
    seen = {}
    duplicates = []

    for path in tqdm(
        sorted(destination.rglob("*.npz")),
        desc="Tekrarlı kesit kontrolü"
    ):
        with np.load(path) as data:
            images = data["images"]
            indices = data["slice_indices"]

            for i, img in enumerate(images):
                key = hashlib.sha256(img.tobytes()).hexdigest()

                current = (
                    path.stem,
                    path.parent.name,
                    int(indices[i])
                )

                if key in seen:
                    previous = seen[key]

                    duplicates.append({
                        "first_patient": previous[0],
                        "second_patient": current[0],
                        "first_split": previous[1],
                        "second_split": current[1],
                        "first_slice": previous[2],
                        "second_slice": current[2],
                        "cross_split": previous[1] != current[1]
                    })
                else:
                    seen[key] = current

    duplicate_df = pd.DataFrame(duplicates)

    duplicate_df.to_csv(
        reports_dir / "brats_tekrar_kontrolu.csv",
        index=False
    )

    print("Benzersiz kesit:", len(seen))
    print("Tekrarlı kesit:", len(duplicates))
    print("Gruplar arası tekrar:",
          sum(d["cross_split"] for d in duplicates))
    print("Kontrol tamamlandı!")

    # Tüm tekrarları denetle; çelişkili maske veya gruplar arası tekrar varsa dur.
    final_report = brats_report.copy()
    final_report["duplicate_removed"] = 0
    for d in duplicates:
        p1 = destination / d["first_split"] / (d["first_patient"] + ".npz")
        p2 = destination / d["second_split"] / (d["second_patient"] + ".npz")
        with np.load(p1) as a, np.load(p2) as b:
            i = np.flatnonzero(a["slice_indices"] == d["first_slice"])[0]
            j = np.flatnonzero(b["slice_indices"] == d["second_slice"])[0]
            if d["cross_split"] or not np.array_equal(a["masks"][i], b["masks"][j]):
                raise ValueError("Gruplar arası tekrar veya çelişkili maske: manuel inceleme gerekli.")
            images, masks, indices = b["images"], b["masks"], b["slice_indices"]
        keep = indices != int(d["second_slice"])
        temp_path = p2.with_suffix(".tmp.npz")
        np.savez_compressed(temp_path, images=images[keep], masks=masks[keep], slice_indices=indices[keep])
        with np.load(temp_path) as check:
            assert len(check["images"]) == len(images) - 1
        os.replace(temp_path, p2)
        idx = final_report["patient_id"] == d["second_patient"]
        final_report.loc[idx, "processed_slices"] -= 1
        final_report.loc[idx, "duplicate_removed"] += 1
        final_report.loc[idx, "tumor_slices"] -= int(np.any(masks[~keep]))
    final_report.to_csv(reports_dir / "brats_final_rapor.csv", index=False)
    figshare = processed_dir
    gazi_path = args.gazi
    contrast_files = sorted(
        p for p in (gazi_path / "data").rglob("*gadolinium_t1w.nii*")
        if "desc-roi" not in p.name
    )

    healthy = [
        p for p in contrast_files
        if 51 <= int(p.parent.name) <= 100
    ]

    assert len(healthy) == 12
    assert len({p.parent.name for p in healthy}) == 12

    train_h, temp_h = train_test_split(
        healthy, test_size=4, random_state=42
    )

    val_h, test_h = train_test_split(
        temp_h, test_size=0.5, random_state=42
    )

    no_tumor_records = []
    seen_images = set()

    # Mevcut Figshare görüntüleriyle tekrar kontrolü
    for p in sorted(figshare.rglob("*.npy")):
        arr = np.load(p).astype(np.float32)
        seen_images.add(
            hashlib.sha256(arr.tobytes()).hexdigest()
        )

    for split, paths in [
        ("train", train_h),
        ("val", val_h),
        ("test", test_h)
    ]:
        out = figshare / split / "No Tumor"
        out.mkdir(parents=True, exist_ok=True)

        for path in paths:
            pid = "Gazi_" + path.parent.name

            scan = nib.as_closest_canonical(nib.load(path))
            volume = scan.get_fdata(dtype=np.float32)

            assert volume.ndim == 3
            assert np.isfinite(volume).all()

            for z in range(volume.shape[2]):
                img = volume[:, :, z].T

                if np.count_nonzero(img) < img.size * 0.10:
                    continue

                if img.max() == img.min():
                    continue

                img = cv2.resize(
                    img, (256, 256),
                    interpolation=cv2.INTER_LINEAR
                )

                img = (img - img.min()) / (
                    img.max() - img.min() + 1e-8
                )

                img = img.astype(np.float32)

                key = hashlib.sha256(
                    img.tobytes()
                ).hexdigest()

                if key in seen_images:
                    continue

                seen_images.add(key)

                target = out / f"{pid}_{z:03d}.npy"
                np.save(target, img)

                no_tumor_records.append({
                    "patient_id": pid,
                    "class_name": "No Tumor",
                    "split": split,
                    "processed_path": str(target)
                })

    no_tumor_df = pd.DataFrame(no_tumor_records)

    assert no_tumor_df.groupby(
        "patient_id"
    )["split"].nunique().max() == 1

    no_tumor_df.to_csv(
        reports_dir / "no_tumor_veri_listesi.csv",
        index=False
    )

    combined_df = pd.concat(
        [clean_df, no_tumor_df],
        ignore_index=True
    )

    final_distribution = pd.crosstab(
        combined_df["class_name"],
        combined_df["split"],
        margins=True
    )

    final_distribution.to_csv(
        reports_dir / "final_sinif_dagilimi.csv"
    )

    print("No Tumor hasta sayısı:",
          no_tumor_df["patient_id"].nunique())

    print("No Tumor görüntü sayısı:", len(no_tumor_df))

    print("\nNihai sınıf dağılımı:")
    print(final_distribution)

    print("\nÖn işleme tamamlandı!")

    assert combined_df.groupby("patient_id")["split"].nunique().max() == 1
    for p in combined_df["processed_path"]:
        arr = np.load(p)
        assert arr.shape == (256, 256) and np.isfinite(arr).all()
        assert arr.min() >= 0 and arr.max() <= 1
    b = final_report.groupby("split")["processed_slices"].sum()
    c = combined_df.groupby("split").size()
    bp = final_report.groupby("split")["patient_id"].nunique()
    fig, ax = plt.subplots(figsize=(12, 10))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")

    def box(x, y, text, color):
        rect = FancyBboxPatch(
            (x-2.4, y-0.48), 4.8, 0.96,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor="#334155",
            linewidth=1.3
        )
        ax.add_patch(rect)
        ax.text(x, y, text, ha="center",
                va="center", fontsize=10)

    def arrow(x, y1, y2):
        ax.annotate(
            "", xy=(x, y2+0.55),
            xytext=(x, y1-0.55),
            arrowprops=dict(arrowstyle="->", lw=1.5)
        )

    ax.set_title(
        "Beyin MR Veri Ön İşleme Akış Diyagramı",
        fontsize=16, fontweight="bold", pad=20
    )

    left = [
        f"BraTS 2020\n{len(final_report)} hasta / {final_report.raw_slices.sum()} ham kesit",
        f"Hasta bazlı ayrım\n{bp['train']} / {bp['val']} / {bp['test']} hasta",
        f"Boş kesitlerin elenmesi\n{final_report.removed_slices.sum()} kesit",
        "256×256 boyutlandırma\nMin-Max normalizasyonu",
        f"Tekrarlı kesit temizliği\n{final_report.duplicate_removed.sum()} kesit elendi",
        f"{b.sum()} temiz kesit\n4 MR kanalı ve tümör maskeleri",
        f"Train: {b['train']} | Val: {b['val']}\nTest: {b['test']}"
    ]
    right = [
        "Figshare + Gazi Brains 2020\nSınıflandırma veri setleri",
        f"Figshare: {clean_df.patient_id.nunique()} hasta / {len(clean_df)} görüntü\nGazi: {no_tumor_df.patient_id.nunique()} sağlıklı hasta",
        "Bozuk ve tekrarlı görüntü kontrolü",
        "Hasta bazlı Train / Val / Test ayrımı",
        "256×256 boyutlandırma\nMin-Max normalizasyonu",
        f"{len(combined_df)} görüntü\n4 sınıf (keşifsel)",
        f"Train: {c['train']} | Val: {c['val']}\nTest: {c['test']}"
    ]
    ys = [8.8, 7.5, 6.2, 4.9, 3.6, 2.3, 1.0]

    for x, items, color in [
        (3, left, "#DBEAFE"),
        (9, right, "#DCFCE7")
    ]:
        for i, (y, text) in enumerate(zip(ys, items)):
            box(x, y, text, color)
            if i < len(ys)-1:
                arrow(x, y, ys[i+1])

    plt.savefig(
        reports_dir / "veri_akisi_600dpi.png",
        dpi=600, bbox_inches="tight",
        facecolor="white"
    )
    plt.close()

    # Sınıf dağılım grafiği
    table = final_distribution.drop(
        index="All", columns="All"
    )[["train", "val", "test"]]

    ax = table.plot(
        kind="bar",
        figsize=(10, 6),
        color=["#2563EB", "#16A34A", "#F59E0B"]
    )

    ax.set_title("Veri Seti Sınıf Dağılımı")
    ax.set_xlabel("Tümör sınıfı")
    ax.set_ylabel("Görüntü sayısı")
    ax.tick_params(axis="x", rotation=0)

    for container in ax.containers:
        ax.bar_label(container, fontsize=9)

    plt.tight_layout()

    plt.savefig(
        reports_dir / "sinif_dagilimi_600dpi.png",
        dpi=600, bbox_inches="tight"
    )

    plt.close()

    print("600 DPI grafikler başarıyla kaydedildi!")

    report_text = f"""# Veri Ön İşleme Geliştirme Raporu
    **Sorumlu:** Umut Ulaş Sayın

    ## Segmentasyon
    - Hasta: {len(final_report)}
    - Ham kesit: {final_report.raw_slices.sum()}
    - Boş kesit: {final_report.removed_slices.sum()}
    - Elenen tekrar: {final_report.duplicate_removed.sum()}
    - Nihai kesit: {b.sum()}
    - Train / Val / Test: {b['train']} / {b['val']} / {b['test']}

    ## Sınıflandırma
    - Figshare: {len(clean_df)} görüntü, {clean_df.patient_id.nunique()} hasta
    - Gazi: {len(no_tumor_df)} görüntü, {no_tumor_df.patient_id.nunique()} hasta
    - Train / Val / Test: {c['train']} / {c['val']} / {c['test']}

    ## Yöntem ve sınırlılıklar
    Hasta bazlı ayrım (seed 42), 256×256, kesit bazlı Min-Max, SHA-256.
    BraTS kanal sırası T1, T1ce, T2, FLAIR; maske etiketleri 0, 1, 2, 4.
    No Tumor farklı kaynaklı ve az hastalıdır; kaynak ile sınıf birbirine karışır.
    Dört sınıflı değerlendirme keşifseldir. Klinik geçerlilik gösterilmemiştir.
    Birebir tekrar kontrolü yakın kopyaları veya veri setleri arası hasta örtüşmesini dışlamaz.
    """
    (reports_dir / "umut_gelistirme_raporu.md").write_text(report_text, encoding="utf-8")
    print("Ön işleme ve raporlama tamamlandı.")


if __name__ == "__main__":
    main()
