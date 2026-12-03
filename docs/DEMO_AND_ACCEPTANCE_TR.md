# Final demo ve kabul kontrolü

## Kurulumdan sonra

`bash scripts/setup.sh` ardından `bash scripts/run_gui.sh`. Tarayıcıda `http://localhost:8501`. V2 sunucusu açıksa önce Ctrl+C veya Windows kısayoluyla ayrı 8503 portunu kullanın. Arayüzde menüler İngilizce, açıklamaları Türkçe sunabilirsiniz. Henüz bu paketin Streamlit tarayıcı testi gerçekleştirilmedi; aşağıdaki akışı kendi WSL ortamınızda tamamlayın.

| Senaryo | Ayar | Beklenen |
|---|---|---|
| Küçük veri | Small, memory, 2, static | 53 dosya, 15 eşleşme |
| Recursive kapalı | Aynı klasör, recursive off | 0 dosya, 0 eşleşme |
| Farklı kelime | Small, network | 30 eşleşme |
| Case sensitive | Small, memory, selected path `edge_cases/uppercase_memory.txt` | 1 dosya, 0 eşleşme |
| Büyük harf | Aynı dosya, MEMORY | 1 dosya, 1 eşleşme |
| Boolean AND | Small, A=memory, B=resource, AND | 14 eşleşme |
| Boolean OR | Small, A=memory, B=network, OR | 45 eşleşme |
| Boolean NOT | Small, A=memory, B=resource, NOT | 1 eşleşme |
| Büyük veri | Large, memory | 100 dosya, 2.000 eşleşme |
| Dengesiz veri | Uneven, memory | 100 dosya, 10.000 eşleşme |
| Performans | 1/2/4/8, static+dynamic, 5 tekrar | Her yapılandırma PASS (digest) |
| Worker Activity | Uneven, 4 thread, önce static sonra dynamic | Toplamlar sabit; işlenen byte dağılımını karşılaştır |
| Önizleme | Sonuç tablosundan satır seç | Satır ve komşuları; aranan ifade mark ile vurgulu |
| CSV | Download shown / Prepare full CSV | UTF-8 BOM, doğru kolonlar ve satır sayısı |
| History | Search, History, Restore, Delete | Önceki filtreler yüklenir, silme çalışır |
| Hata | Geçersiz klasör veya boş sorgu | Anlaşılır hata, başarılı sonuç olarak gösterilmez |

## Sunum önerisi (6–8 dakika)

1. Berkay: V3 arayüzü ve C++/JSON bağlantısını gösterir. Küçük veri ile filtreleme, önizleme, CSV ve geçmiş.
2. Zehra: AND/OR/NOT mantığı, satır bazlı doğruluk, büyük-küçük harf ve edge case testleri.
3. Umut: Static round-robin ve dynamic atomic work queue; Uneven veri kümesinde worker byte grafiği ve otomatik benchmark; thread overhead, mutex, join.
4. Ortak: `ctest` çıktısı, gerçek GitHub PR'ları ve final rapor kanıtları.

Kısa teknik anlatım: "Static yöntem dosyaları önceden dağıtır. Dynamic yöntemde işini bitiren worker atomic indeks ile sıradaki dosyayı alır. Her worker yerel sonuç tutar, mutex ile ortak sonuca aktarır ve join ile tüm thread'lerin bitmesini bekleriz. Küçük veride overhead baskın olabilir. Dengesiz dosyalarda dinamik atama yük dağılımını iyileştirebilir."

## Teslimden önce tamamlanacaklar

- [ ] Yerel WSL ortamında kurulum ve üç CTest grubu tekrar geçti.
- [ ] `python tests/test_streamlit.py` (Streamlit kurulu ortamda) geçti.
- [ ] Tarayıcıda bütün senaryolar ve Windows kısayolu doğrulandı.
- [ ] V2'nin orijinal kaynak kodları ile farklar incelendi, istenmeyen dosya kaybı yok.
- [ ] Kendi makinenizde 120 ölçüm tekrarlandı ve `benchmark_results/` saklandı.
- [ ] Gerçek ekran görüntüleri kaydedildi (Small, Large, Uneven, benchmark, worker grafiği, boolean, CSV/history).
- [ ] Her ekip üyesi kendi modülünü inceledi, açıklayabiliyor ve gerçek katkısı belgelendi.
- [ ] Hoca rapor şablonu ile rapor tamamlandı, sınırlamalar ve test ortamı belirtildi.
- [ ] PR incelemeleri, CI ve son main commit doğrulandı; release etiketi oluşturuldu.
