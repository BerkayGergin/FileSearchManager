# Windows masaüstü kısayolu — V3

1. ZIP dosyasını tamamen ayıkla. Ubuntu WSL içinde proje `~/FileSearchManager_V3` veya V3 entegrasyonundan sonra `~/FileSearchManager` konumunda olmalı.
2. Ubuntu terminalinde ilgili klasöre girip `bash scripts/setup.sh` çalıştır. Bu işlem C++ derleme, Python bağımlılıkları, veri üretimi ve testleri yapar.
3. Windows Explorer'da `Install_Desktop_Shortcut.bat` dosyasına çift tıkla. Windows yönetici izni gerekmez. Başlatıcı `%LOCALAPPDATA%\FileSearchManagerV3\Start_V3.bat` konumuna kopyalanır ve masaüstünde `FileSearchManager V3.lnk` oluşturulur.
4. Kısayola çift tıkla. Sunucu hazır olduğunda varsayılan tarayıcı `http://localhost:8503` adresini açar. Terminali açık tut. Durdurmak için Ctrl+C kullan.

Kısayol V3_RELEASE işaretini arar ve önce entegrasyon yapılmış `~/FileSearchManager`, yoksa `~/FileSearchManager_V3` klasörünü seçer. WSL dağıtımı varsayılan olarak Ubuntu'dur; `wsl -l -v` ile kontrol et. Farklıysa ZIP içindeki Start_V3.bat dosyasındaki WSL_DISTRO değerini düzenleyip kurulum dosyasını yeniden çalıştır. Kısayol için 8503 portu seçilmiştir; eski 8501 portu elle başlatmada korunur. 8503 kullanımda ise mevcut sunucuyu durdur. Kurulum hatasında Ubuntu'da `bash scripts/run_gui.sh 8503` ile teşhis yap.

Kaldırmak için masaüstü kısayolunu ve `%LOCALAPPDATA%\FileSearchManagerV3` klasörünü sil. Bu işlem Ubuntu projesini silmez. Windows davranışı gerçek Windows makinesinde doğrulanmalıdır; bu dosyalar Linux ortamında hazırlanmıştır.
