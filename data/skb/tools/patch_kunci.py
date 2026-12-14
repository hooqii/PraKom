"""Ringkas teks kunci yang terlalu panjang (makna tetap). Jalankan sekali."""
import json, pathlib
K = {
"IE-008": "Mengkaji kelengkapan komponen, keselarasan dengan strategi bisnis, prioritas, roadmap, pembiayaan, dan evaluasi strategi sebelumnya, lalu menetapkan rekomendasi perbaikan",
"IE-021": "standar TI yang menjadi kontrol dan pedoman dalam merencanakan hingga memonitor TI organisasi",
"IE-035": "Strategi SI demand oriented dan application focused, sedangkan strategi TI supply oriented dan technology focused",
"ML-015": "jumlah ketidaksesuaian isi katalog dengan kondisi nyata",
"ML-027": "dilengkapi change proposal (dampak bisnis & finansial) yang disetujui top level management",
"ML-034": "Tiket dikembalikan ke service desk untuk dikonfirmasi ke pengguna sebelum ditutup, atau ditutup otomatis bila tak ada respons",
"ML-035": "Ini known error; restart terjadwal adalah workaround yang dicatat di KEDB hingga solusi permanen diterapkan",
"PD-005": "kebijakan memandu apa yang boleh/tidak boleh, standar mengatur rinci bagaimana melakukannya, dan prosedur memuat langkah aktivitas beserta input-output",
"PD-028": "menganggapnya anomali perilaku akses dan mengeskalasi: memperingatkan pengguna serta memberi tahu penanggung jawab data",
"MR-006": "prinsip, kepemimpinan dan komitmen, serta proses dan tata kelola",
"MR-013": "merupakan konsultasi, yaitu mencari umpan balik dan informasi untuk keputusan",
"MR-023": "ambang batas minimum besaran risiko yang harus ditangani per kategori",
"MR-024": "Q dan R ditangani; prioritas keduanya ditentukan melalui expert judgement",
"MR-031": "Menyatakan residual di bawah selera risiko; tidak perlu penanganan lanjutan, tetap dipantau",
}
root = pathlib.Path(__file__).resolve().parent.parent / "soal"
for f in sorted(root.glob("*.json")):
    qs = json.loads(f.read_text())
    for q in qs:
        if q["id"] in K: q["opsi"][q["kunci"]] = K[q["id"]]
    f.write_text(json.dumps(qs, ensure_ascii=False, indent=1))
print("ok", len(K))
