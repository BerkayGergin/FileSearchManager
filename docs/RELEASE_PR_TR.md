# V3 final entegrasyonu ve Pull Request

Bu kılavuz mevcut Git geçmişini korur. ZIP bağımsız bir release candidate'tır; GitHub deposunun son haliyle bire bir karşılaştırılmış değildir. Kaynakları gözden geçirmeden merge etmeyin. Aşağıdaki adımları Ubuntu WSL içinde uygulayın; tüm komutları tek seferde yapıştırmayın.

## 1. Hazırlık

Yeni ZIP'i `~/FileSearchManager_V3` konumuna ayıkla. Eski repo `~/FileSearchManager` olarak kalır. V2 kaynaklarında kaydedilmemiş değişiklik varsa önce ekipçe çözün. Benchmark gibi üretilmiş verileri Git'e eklemeyin.

```bash
cd ~/FileSearchManager
git remote -v
git status --short --branch
git switch main
git pull --ff-only origin main
git switch -c release/v3-final
```

## 2. Farkları incele, kontrollü olarak taşı

```bash
V3="$HOME/FileSearchManager_V3"
python3 "$V3/scripts/integrate_v3.py" "$PWD"
```

Bu komut yalnızca planı gösterir. Kaynak dosyalarında değişiklik önerir, aynı adlı mevcut sample dosyalarını korur, `.gitignore` kurallarını birleştirir. Mevcut CI dosyasını değiştirmek yerine gerektiğinde `v3-ci.yml` kullanır. Çıktıyı ekipçe inceleyin, özellikle API ve test uyumluluğu farklarını. Hazır olduğunuzda:

```bash
python3 "$V3/scripts/integrate_v3.py" "$PWD" --apply
git status --short
git diff --stat
git diff
```

Script main üzerinde çalışmaz, force push veya silme yapmaz, farklı içerikli untracked dosyaları değiştirmeyi reddeder. Bir hata olursa durun; tekrar çalıştırmadan önce durumunu inceleyin. Mevcut sample içerikleri aday paketle farklıysa beklenen eşleşme sayıları değişebilir; testleri dürüstçe güncelleyin. Eski test dosyalarını silmeden koruyun; varsa eski API bağımlılıklarını uyarlayın.

## 3. Test ve commit

```bash
bash scripts/setup.sh
.venv/bin/python tests/test_streamlit.py
python3 scripts/benchmark.py --dataset all --repeats 5
```

GUI ve kısayolu ayrıca elle doğrulayın. Sonra yalnızca V3 değişikliklerini stage edin; `git status` ve `git diff --cached` ile kontrol edin. Örneğin:

```bash
git add -A -- include src gui scripts tests docs evidence samples .github/workflows README.md CMakeLists.txt requirements.txt .gitignore V3_RELEASE Start_V3.bat Install_Desktop_Shortcut.bat
git diff --cached --stat
git diff --cached
git commit -m "feat: integrate FileSearchManager V3 final release candidate"
git push -u origin release/v3-final
```

Önceden yapılmış kişisel değişiklikleri veya veri dosyalarını yanlışlıkla stage etmeyin. Gerekirse `git restore --staged <file>` ile staging alanından çıkartın. Bu komut working tree içeriğini silmez. GitHub hesap erişimi ve repo yazma izni gerekir.

## 4. PR ve merge

GitHub'da Pull requests > New pull request; base `main`, compare `release/v3-final`. Başlık ve açıklama `docs/PULL_REQUEST_V3.md` dosyasında. Review isteyin, checklist'i yalnızca doğrulanmış kontroller için işaretleyin. Actions testleri ve ekip onayı başarılıysa Merge pull request > Confirm merge. GitHub ayarları izin veriyorsa merge commit geçmişi korur. Birleştirme yetkiniz yoksa repo sahibinden onay isteyin.

Sonra `git switch main` ve `git pull --ff-only origin main` ile son sürümü alın. Gerçekten doğrulanmış final commit üzerinde, etiket daha önce yoksa `git tag -a v3.0.0 -m "FileSearchManager V3.0 final release"` ve `git push origin v3.0.0` kullanabilirsiniz. Herhangi bir uzak PR, merge veya tag bu paketin hazırlanması sırasında oluşturulmadı.
