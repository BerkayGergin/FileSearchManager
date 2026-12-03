# Ekip ve GitHub entegrasyon planı

Bu bağımsız V3 paketinde rol dağılımı bir **öneridir**, ekip üyelerinin gerçekten yaptıkları katkıların kaydı değildir. Önce her üye kendi modülünü incelesin, test etsin ve gerekli değişiklikleri kendi hesabından gerçek commit olarak oluştursun. Yapılmamış katkıyı raporda yapılmış gibi göstermeyin.

| Sorumlu | İnceleme ve gerçek katkı | Dosyalar |
|---|---|---|
| Umut | Concurrency, scheduling, worker stats, veri üretimi ve benchmark | `include/parallel_search.hpp`, `src/parallel_search.cpp`, `scripts/generate_benchmark.py`, `scripts/benchmark.py` |
| Zehra | Matcher, Boolean semantiği, edge case ve correctness | `include/search.hpp`, `src/search.cpp`, `tests/test_core.cpp`, `tests/test_integration.py` |
| Berkay | Scanner, CLI/JSON, Streamlit, history/preview/export, kurulum | `include/file_scanner.hpp`, `src/file_scanner.cpp`, `src/main.cpp`, `gui/`, `CMakeLists.txt`, `requirements.txt`, `scripts/*.sh`, `.github/workflows/ci.yml` |

## Güvenli başlangıç

1. V3 ZIP'ini `~/FileSearchManager_V3` gibi ayrı klasöre çıkartın. Eski `~/FileSearchManager` dizinini değiştirmeyin.
2. V3'ü derleyip test edin. Sonra mevcut repo durumu ve kaynaklarını karşılaştırın.

```bash
cd ~/FileSearchManager
git status --short --branch
git switch main
git pull --ff-only origin main
git log --oneline -10
git diff --no-index include ~/FileSearchManager_V3/include || true
git diff --no-index src ~/FileSearchManager_V3/src || true
```

`git diff --no-index` fark bulununca 1 döndürür. Kaydedilmemiş değişiklik varsa branch değiştirmeden durun. Kendi verilerinizi ve mevcut V2 corpus dosyalarını koruyun. Bu paketin sentetik corpus'u bağımsız testler içindir; orijinal corpus'u gereksiz yere değiştirmeyin.

## Branch/PR sırası

1. `feat/v3-contract`: ortak API, CLI seçenekleri ve JSON sözleşmesi üzerinde anlaşın. Uygulama bağımlılıklarını dikkate alarak uyumlu değişiklikleri birlikte gözden geçirin.
2. `feat/umut-v3-scheduling`: yeni scheduler, benchmark, metrikler. SearchResult türü `search.hpp` içinde olduğundan Zehra ile koordinasyon.
3. `feat/zehra-v3-search`: Boolean matcher ve doğruluk testleri. Her PR diğer modüllerle derlenebilmeli; bağımlı değişiklikleri gerekirse tek entegrasyon PR'ında tutun.
4. `feat/berkay-v3-interface`: CLI, GUI, kurulum, export ve history. C++ JSON alanlarını doğrulayın.
5. `release/v3-validation`: tüm değişiklikleri içeren test branch'i, gerçek benchmark, README ve kabul testleri. Merge öncesi test ve ekip review.

Örnek (kendi değişiklikleri gerçekten yapıldıktan sonra):

```bash
git switch -c feat/umut-v3-scheduling
git diff
git add include/parallel_search.hpp src/parallel_search.cpp scripts/benchmark.py scripts/generate_benchmark.py
git diff --cached
git commit -m "feat: add dynamic scheduling and worker statistics"
git push -u origin feat/umut-v3-scheduling
```

Bu komutlar otomatik entegrasyon yapmaz; önce kaynakları review ederek gerçek değişiklikleri branch'e uygulamak gerekir. Paket kaynakları canlı V2 ile bire bir karşılaştırılmadığı için körlemesine `cp -r` veya force push yapmayın. Üretilen benchmark verileri ve kullanıcı geçmişi `.gitignore` kapsamındadır. Son commit, CI, rapor ve yerel testler doğrulandıktan sonra:

```bash
git switch main
git pull --ff-only origin main
git tag -a v3.0.0 -m "FileSearchManager final release"
git push origin v3.0.0
```

Tag'i yalnızca gerçekten final olan commit üzerinde oluşturun; bu ZIP hazırlanırken repo erişimi olmadığından herhangi bir remote commit, PR veya tag yaratılmadı.


Hazır tek release PR akışı için [RELEASE_PR_TR.md](RELEASE_PR_TR.md) ve [PULL_REQUEST_V3.md](PULL_REQUEST_V3.md) belgelerini kullanın.
