"""3.9: LANGUAGE switch. Simple string table; English is the key. Brand names, game/app names, (TM) and catalog text are never translated."""
LANGS = [("en", "English"), ("es", "Español"), ("ja", "日本語"), ("zh", "简体中文"), ("ko", "한국어"),
         ("ro", "Română"), ("tr", "Türkçe"), ("hy", "Հայերեն"), ("de", "Deutsch")]
FONTS = {
    "ja": "'Segoe UI', 'Yu Gothic UI', 'Meiryo', 'Yu Gothic', 'MS Gothic'",
    "zh": "'Segoe UI', 'Microsoft YaHei UI', 'Microsoft YaHei', 'SimSun'",
    "ko": "'Segoe UI', 'Malgun Gothic', 'Gulim'",
    "hy": "'Segoe UI', 'Sylfaen', 'Arial Unicode MS'",
}
DEFAULT_FONTS = "'Segoe UI Variable Text', 'Segoe UI', 'Inter', 'Yu Gothic UI', 'Meiryo', 'Arial'"
CURRENT = "en"

# order of columns: es, ja, zh, ko, ro, tr, hy, de
T = {
"HOME": ("INICIO", "ホーム", "主页", "홈", "ACASĂ", "ANA SAYFA", "ԳԼԽԱՎՈՐ", "START"),
"STORE": ("TIENDA", "ストア", "商店", "스토어", "MAGAZIN", "MAĞAZA", "ԽԱՆՈՒԹ", "STORE"),
"LIBRARY": ("BIBLIOTECA", "ライブラリ", "库", "라이브러리", "BIBLIOTECĂ", "KİTAPLIK", "ԳՐԱԴԱՐԱՆ", "BIBLIOTHEK"),
"DOWNLOADS": ("DESCARGAS", "ダウンロード", "下载", "다운로드", "DESCĂRCĂRI", "İNDİRMELER", "ՆԵՐԲԵՌՆՈՒՄՆԵՐ", "DOWNLOADS"),
"EX CONNECT": ("EX CONNECT", "EX CONNECT", "EX CONNECT", "EX CONNECT", "EX CONNECT", "EX CONNECT", "EX CONNECT", "EX CONNECT"),
"GAMES": ("JUEGOS", "ゲーム", "游戏", "게임", "JOCURI", "OYUNLAR", "ԽԱՂԵՐ", "SPIELE"),
"APPS & TOOLS": ("APPS Y HERRAMIENTAS", "アプリとツール", "应用和工具", "앱 및 도구", "APLICAȚII ȘI INSTRUMENTE", "UYGULAMALAR VE ARAÇLAR", "ՀԱՎԵԼՎԱԾՆԵՐ ԵՎ ԳՈՐԾԻՔՆԵՐ", "APPS & TOOLS"),
"EBOOKS": ("LIBROS", "電子書籍", "电子书", "전자책", "E-BOOKURI", "E-KİTAPLAR", "ԷԼ. ԳՐՔԵՐ", "E-BOOKS"),
"UPDATES": ("ACTUALIZACIONES", "更新", "更新", "업데이트", "ACTUALIZĂRI", "GÜNCELLEMELER", "ԹԱՐՄԱՑՈՒՄՆԵՐ", "UPDATES"),
"SETTINGS": ("AJUSTES", "設定", "设置", "설정", "SETĂRI", "AYARLAR", "ԿԱՐԳԱՎՈՐՈՒՄՆԵՐ", "EINSTELLUNGEN"),
"Settings": ("Ajustes", "設定", "设置", "설정", "Setări", "Ayarlar", "Կարգավորումներ", "Einstellungen"),
"FULLSCREEN": ("PANTALLA COMPLETA", "全画面", "全屏", "전체 화면", "ECRAN COMPLET", "TAM EKRAN", "ԼԻԱՎԱՀԱՆ", "VOLLBILD"),
"EXIT FULLSCREEN": ("SALIR DE PANTALLA COMPLETA", "全画面を終了", "退出全屏", "전체 화면 종료", "IEȘI DIN ECRAN COMPLET", "TAM EKRANDAN ÇIK", "ԴՈՒՐՍ ԳԱԼ ԼԻԱՎԱՀԱՆԻՑ", "VOLLBILD BEENDEN"),
"Fullscreen (F11)": ("Pantalla completa (F11)", "全画面 (F11)", "全屏 (F11)", "전체 화면 (F11)", "Ecran complet (F11)", "Tam ekran (F11)", "Լիաէկրան (F11)", "Vollbild (F11)"),
"Exit fullscreen (F11 or Esc)": ("Salir de pantalla completa (F11 o Esc)", "全画面を終了 (F11 または Esc)", "退出全屏 (F11 或 Esc)", "전체 화면 종료 (F11 또는 Esc)", "Ieși din ecran complet (F11 sau Esc)", "Tam ekrandan çık (F11 veya Esc)", "Դուրս գալ լիաէկրանից (F11 կամ Esc)", "Vollbild beenden (F11 oder Esc)"),
"Search the store": ("Buscar en la tienda", "ストアを検索", "搜索商店", "스토어 검색", "Caută în magazin", "Mağazada ara", "Որոնել խանութում", "Store durchsuchen"),
"Search your library": ("Buscar en tu biblioteca", "ライブラリを検索", "搜索库", "라이브러리 검색", "Caută în bibliotecă", "Kitaplıkta ara", "Որոնել գրադարանում", "Bibliothek durchsuchen"),
"Your EX ACCOUNT": ("Tu EX ACCOUNT", "あなたの EX ACCOUNT", "你的 EX ACCOUNT", "내 EX ACCOUNT", "EX ACCOUNT-ul tău", "EX ACCOUNT'unuz", "Ձեր EX ACCOUNT-ը", "Dein EX ACCOUNT"),
"Open EX ACCOUNT": ("Abrir EX ACCOUNT", "EX ACCOUNT を開く", "打开 EX ACCOUNT", "EX ACCOUNT 열기", "Deschide EX ACCOUNT", "EX ACCOUNT'u aç", "Բացել EX ACCOUNT-ը", "EX ACCOUNT öffnen"),
"EDIT EX ACCOUNT": ("EDITAR EX ACCOUNT", "EX ACCOUNT を編集", "编辑 EX ACCOUNT", "EX ACCOUNT 편집", "EDITEAZĂ EX ACCOUNT", "EX ACCOUNT'U DÜZENLE", "ԽՄԲԱԳՐԵԼ EX ACCOUNT-Ը", "EX ACCOUNT BEARBEITEN"),
"Edit EX ACCOUNT": ("Editar EX ACCOUNT", "EX ACCOUNT を編集", "编辑 EX ACCOUNT", "EX ACCOUNT 편집", "Editează EX ACCOUNT", "EX ACCOUNT'u düzenle", "Խմբագրել EX ACCOUNT-ը", "EX ACCOUNT bearbeiten"),
"EX ACCOUNT saved": ("EX ACCOUNT guardado", "EX ACCOUNT を保存しました", "EX ACCOUNT 已保存", "EX ACCOUNT 저장됨", "EX ACCOUNT salvat", "EX ACCOUNT kaydedildi", "EX ACCOUNT-ը պահպանվեց", "EX ACCOUNT gespeichert"),
"Updates for your games and apps (checks now)": ("Actualizaciones de tus juegos y apps (comprueba ahora)", "ゲームとアプリの更新 (今すぐ確認)", "游戏和应用的更新 (立即检查)", "게임 및 앱 업데이트 (지금 확인)", "Actualizări pentru jocurile și aplicațiile tale (verifică acum)", "Oyun ve uygulamalarınızın güncellemeleri (şimdi denetle)", "Ձեր խաղերի և հավելվածների թարմացումները (ստուգել հիմա)", "Updates für deine Spiele und Apps (jetzt prüfen)"),
"Store update": ("Actualización de la tienda", "ストアの更新", "商店更新", "스토어 업데이트", "Actualizare magazin", "Mağaza güncellemesi", "Խանութի թարմացում", "Store-Update"),
"FRIENDS": ("AMIGOS", "フレンド", "好友", "친구", "PRIETENI", "ARKADAŞLAR", "ԸՆԿԵՐՆԵՐ", "FREUNDE"),
"Open HYPERION CHAT": ("Abrir HYPERION CHAT", "HYPERION CHAT を開く", "打开 HYPERION CHAT", "HYPERION CHAT 열기", "Deschide HYPERION CHAT", "HYPERION CHAT'i aç", "Բացել HYPERION CHAT-ը", "HYPERION CHAT öffnen"),
"No friends yet. Open HYPERION CHAT and share your friend code.": ("Aún no tienes amigos. Abre HYPERION CHAT y comparte tu código de amigo.", "まだフレンドがいません。HYPERION CHAT を開いてフレンドコードを共有しましょう。", "还没有好友。打开 HYPERION CHAT 并分享你的好友代码。", "아직 친구가 없습니다. HYPERION CHAT을 열고 친구 코드를 공유하세요.", "Încă nu ai prieteni. Deschide HYPERION CHAT și trimite codul tău de prieten.", "Henüz arkadaş yok. HYPERION CHAT'i aç ve arkadaş kodunu paylaş.", "Դեռ ընկերներ չկան։ Բացեք HYPERION CHAT-ը և կիսվեք ձեր ընկերոջ կոդով։", "Noch keine Freunde. Öffne HYPERION CHAT und teile deinen Freundescode."),
"YOUR FRIEND CODE": ("TU CÓDIGO DE AMIGO", "あなたのフレンドコード", "你的好友代码", "내 친구 코드", "CODUL TĂU DE PRIETEN", "ARKADAŞ KODUN", "ՁԵՐ ԸՆԿԵՐՈՋ ԿՈԴԸ", "DEIN FREUNDESCODE"),
"Copy friend code": ("Copiar código de amigo", "フレンドコードをコピー", "复制好友代码", "친구 코드 복사", "Copiază codul de prieten", "Arkadaş kodunu kopyala", "Պատճենել ընկերոջ կոդը", "Freundescode kopieren"),
"Copied": ("Copiado", "コピーしました", "已复制", "복사됨", "Copiat", "Kopyalandı", "Պատճենվեց", "Kopiert"),
"Enter a friend's code": ("Introduce el código de un amigo", "フレンドのコードを入力", "输入好友的代码", "친구의 코드 입력", "Introdu codul unui prieten", "Bir arkadaşın kodunu gir", "Մուտքագրեք ընկերոջ կոդը", "Code eines Freundes eingeben"),
"Add": ("Añadir", "追加", "添加", "추가", "Adaugă", "Ekle", "Ավելացնել", "Hinzufügen"),
"Adding…": ("Añadiendo…", "追加中…", "正在添加…", "추가 중…", "Se adaugă…", "Ekleniyor…", "Ավելացվում է…", "Wird hinzugefügt…"),
"Friend added.": ("Amigo añadido.", "フレンドを追加しました。", "已添加好友。", "친구가 추가되었습니다.", "Prieten adăugat.", "Arkadaş eklendi.", "Ընկերն ավելացվեց։", "Freund hinzugefügt."),
"Add a friend with their friend code, then pick them to chat.": ("Añade a un amigo con su código de amigo y luego elígelo para chatear.", "フレンドコードでフレンドを追加し、選んでチャットしましょう。", "用好友代码添加好友，然后选择对方聊天。", "친구 코드로 친구를 추가한 뒤 선택해서 채팅하세요.", "Adaugă un prieten cu codul lui, apoi alege-l pentru a discuta.", "Bir arkadaşı arkadaş koduyla ekle, sonra sohbet için onu seç.", "Ավելացրեք ընկերոջը նրա կոդով, ապա ընտրեք նրան՝ զրուցելու համար։", "Füge einen Freund mit seinem Freundescode hinzu und wähle ihn dann zum Chatten aus."),
"Messages vanish after 24h": ("Los mensajes desaparecen tras 24 h", "メッセージは24時間後に消えます", "消息将在 24 小时后消失", "메시지는 24시간 후 사라집니다", "Mesajele dispar după 24 h", "Mesajlar 24 saat sonra kaybolur", "Հաղորդագրություններն անհետանում են 24 ժամ անց", "Nachrichten verschwinden nach 24 Std."),
"Write a message": ("Escribe un mensaje", "メッセージを入力", "写消息", "메시지 입력", "Scrie un mesaj", "Bir mesaj yaz", "Գրեք հաղորդագրություն", "Nachricht schreiben"),
"Send": ("Enviar", "送信", "发送", "보내기", "Trimite", "Gönder", "Ուղարկել", "Senden"),
"Online": ("En línea", "オンライン", "在线", "온라인", "Online", "Çevrimiçi", "Առցանց", "Online"),
"Offline": ("Desconectado", "オフライン", "离线", "오프라인", "Offline", "Çevrimdışı", "Անցանց", "Offline"),
"Connecting": ("Conectando", "接続中", "连接中", "연결 중", "Se conectează", "Bağlanıyor", "Միանում է", "Verbindung wird hergestellt"),
"Connecting…": ("Conectando…", "接続中…", "连接中…", "연결 중…", "Se conectează…", "Bağlanıyor…", "Միանում է…", "Verbindung wird hergestellt…"),
"FEATURED & RECOMMENDED": ("DESTACADOS Y RECOMENDADOS", "注目＆おすすめ", "精选与推荐", "추천 및 인기", "RECOMANDATE", "ÖNE ÇIKANLAR VE ÖNERİLENLER", "ԸՆՏՐՎԱԾ ԵՎ ԱՌԱՋԱՐԿՎՈՂ", "EMPFOHLEN"),
"FEATURED": ("DESTACADO", "注目", "精选", "추천", "RECOMANDAT", "ÖNE ÇIKAN", "ԸՆՏՐՎԱԾ", "EMPFOHLEN"),
"GET": ("OBTENER", "入手", "获取", "받기", "OBȚINE", "AL", "ՍՏԱՆԱԼ", "HOLEN"),
"FEATURED / RECOMMENDED": ("DESTACADO / RECOMENDADO", "注目 / おすすめ", "精选 / 推荐", "추천 / 인기", "RECOMANDAT / RECOMANDAT", "ÖNE ÇIKAN / ÖNERİLEN", "ԸՆՏՐՎԱԾ / ԱՌԱՋԱՐԿՎՈՂ", "EMPFOHLEN / EMPFOHLEN"),
"SPOTLIGHT": ("EN FOCO", "スポットライト", "焦点", "스포트라이트", "ÎN PRIM-PLAN", "ÖNE ÇIKAN", "ՈՒՇԱԴՐՈՒԹՅԱՆ ԿԵՆՏՐՈՆՈՒՄ", "SPOTLIGHT"),
"INSTALL": ("INSTALAR", "インストール", "安装", "설치", "INSTALEAZĂ", "YÜKLE", "ՏԵՂԱԴՐԵԼ", "INSTALLIEREN"),
"Install": ("Instalar", "インストール", "安装", "설치", "Instalează", "Yükle", "Տեղադրել", "Installieren"),
"PLAY": ("JUGAR", "プレイ", "开始", "플레이", "JOACĂ", "OYNA", "ԽԱՂԱԼ", "SPIELEN"),
"PLAYING": ("JUGANDO", "プレイ中", "运行中", "플레이 중", "ÎN JOC", "OYNANIYOR", "ԽԱՂՈՒՄ Է", "LÄUFT"),
"Play": ("Jugar", "プレイ", "开始", "플레이", "Joacă", "Oyna", "Խաղալ", "Spielen"),
"QUICK RESUME  ·  RECENTLY PLAYED": ("REANUDACIÓN RÁPIDA  ·  JUGADO RECIENTEMENTE", "クイック再開  ·  最近プレイ", "快速恢复  ·  最近玩过", "빠른 재개  ·  최근 플레이", "RELUARE RAPIDĂ  ·  JUCAT RECENT", "HIZLI DEVAM  ·  SON OYNANAN", "ԱՐԱԳ ՇԱՐՈՒՆԱԿՈՒՄ  ·  ՎԵՐՋԵՐՍ ԽԱՂԱՑԱԾ", "QUICK RESUME  ·  ZULETZT GESPIELT"),
"NEW": ("NUEVO", "新着", "新", "신규", "NOU", "YENİ", "ՆՈՐ", "NEU"),
"Free": ("Gratis", "無料", "免费", "무료", "Gratuit", "Ücretsiz", "Անվճար", "Kostenlos"),
"CATEGORY": ("CATEGORÍA", "カテゴリ", "类别", "카테고리", "CATEGORIE", "KATEGORİ", "ԿԱՏԵԳՈՐԻԱ", "KATEGORIE"),
"GENRE": ("GÉNERO", "ジャンル", "类型", "장르", "GEN", "TÜR", "ԺԱՆՐ", "GENRE"),
"LATEST VERSION": ("ÚLTIMA VERSIÓN", "最新バージョン", "最新版本", "최신 버전", "ULTIMA VERSIUNE", "SON SÜRÜM", "ՎԵՐՋԻՆ ՏԱՐԲԵՐԱԿ", "NEUESTE VERSION"),
"INSTALLED": ("INSTALADO", "インストール済み", "已安装", "설치됨", "INSTALAT", "YÜKLÜ", "ՏԵՂԱԴՐՎԱԾ", "INSTALLIERT"),
"DOWNLOAD SIZE": ("TAMAÑO DE DESCARGA", "ダウンロードサイズ", "下载大小", "다운로드 크기", "DIMENSIUNE DESCĂRCARE", "İNDİRME BOYUTU", "ՆԵՐԲԵՌՆՄԱՆ ՉԱՓ", "DOWNLOADGRÖSSE"),
"DEVELOPER": ("DESARROLLADOR", "開発元", "开发者", "개발자", "DEZVOLTATOR", "GELİŞTİRİCİ", "ՄՇԱԿՈՂ", "ENTWICKLER"),
"PUBLISHER": ("EDITOR", "発売元", "发行商", "배급사", "EDITOR", "YAYINCI", "ՀՐԱՏԱՐԱԿԻՉ", "HERAUSGEBER"),
"RELEASE DATE": ("FECHA DE LANZAMIENTO", "リリース日", "发行日期", "출시일", "DATA LANSĂRII", "ÇIKIŞ TARİHİ", "ԹՈՂԱՐԿՄԱՆ ԱՄՍԱԹԻՎ", "ERSCHEINUNGSDATUM"),
"LICENSE": ("LICENCIA", "ライセンス", "许可", "라이선스", "LICENȚĂ", "LİSANS", "ԼԻՑԵՆԶԻԱ", "LIZENZ"),
"PLATFORM": ("PLATAFORMA", "プラットフォーム", "平台", "플랫폼", "PLATFORMĂ", "PLATFORM", "ՀԱՐԹԱԿ", "PLATTFORM"),
"SOURCE": ("ORIGEN", "ソース", "来源", "출처", "SURSĂ", "KAYNAK", "ԱՂԲՅՈՒՐ", "QUELLE"),
"Not installed": ("No instalado", "未インストール", "未安装", "설치되지 않음", "Neinstalat", "Yüklü değil", "Տեղադրված չէ", "Nicht installiert"),
"UPCOMING DLC": ("DLC PRÓXIMAMENTE", "近日配信 DLC", "即将推出的 DLC", "출시 예정 DLC", "DLC ÎN CURÂND", "YAKINDA DLC", "ՇՈՒՏՈՎ՝ DLC", "DEMNÄCHST: DLC"),
"UPCOMING CONTENT": ("CONTENIDO PRÓXIMAMENTE", "近日配信コンテンツ", "即将推出的内容", "출시 예정 콘텐츠", "CONȚINUT ÎN CURÂND", "YAKINDA GELECEK İÇERİK", "ՇՈՒՏՈՎ՝ ԲՈՎԱՆԴԱԿՈՒԹՅՈՒՆ", "DEMNÄCHST"),
"WISHLIST NOW": ("AÑADIR A DESEADOS", "ウィッシュリストに追加", "加入愿望单", "위시리스트에 추가", "ADAUGĂ LA LISTA DE DORINȚE", "İSTEK LİSTESİNE EKLE", "ԱՎԵԼԱՑՆԵԼ ՑԱՆԿՈՒԹՅՈՒՆՆԵՐԻ ՑԱՆԿ", "AUF DIE WUNSCHLISTE"),
"✓ WISHLISTED": ("✓ EN DESEADOS", "✓ ウィッシュリスト済み", "✓ 已加入愿望单", "✓ 위시리스트에 있음", "✓ ÎN LISTA DE DORINȚE", "✓ İSTEK LİSTESİNDE", "✓ ՑԱՆԿՈՒԹՅՈՒՆՆԵՐԻ ՑԱՆԿՈՒՄ", "✓ AUF DER WUNSCHLISTE"),
"Remove from your wishlist": ("Quitar de tu lista de deseos", "ウィッシュリストから削除", "从愿望单移除", "위시리스트에서 제거", "Elimină din lista de dorințe", "İstek listesinden çıkar", "Հեռացնել ցանկությունների ցանկից", "Von der Wunschliste entfernen"),
"ABOUT THIS GAME": ("ACERCA DE ESTE JUEGO", "このゲームについて", "关于此游戏", "이 게임 정보", "DESPRE ACEST JOC", "BU OYUN HAKKINDA", "ԱՅՍ ԽԱՂԻ ՄԱՍԻՆ", "ÜBER DIESES SPIEL"),
"ABOUT THIS APP": ("ACERCA DE ESTA APP", "このアプリについて", "关于此应用", "이 앱 정보", "DESPRE ACEASTĂ APLICAȚIE", "BU UYGULAMA HAKKINDA", "ԱՅՍ ՀԱՎԵԼՎԱԾԻ ՄԱՍԻՆ", "ÜBER DIESE APP"),
"ABOUT THIS BOOK": ("ACERCA DE ESTE LIBRO", "この本について", "关于本书", "이 책 정보", "DESPRE ACEASTĂ CARTE", "BU KİTAP HAKKINDA", "ԱՅՍ ԳՐՔԻ ՄԱՍԻՆ", "ÜBER DIESES BUCH"),
"FEATURES": ("CARACTERÍSTICAS", "特徴", "功能", "특징", "CARACTERISTICI", "ÖZELLİKLER", "ԱՌԱՆՁՆԱՀԱՏԿՈՒԹՅՈՒՆՆԵՐ", "FUNKTIONEN"),
"GALLERY": ("GALERÍA", "ギャラリー", "图库", "갤러리", "GALERIE", "GALERİ", "ՊԱՏԿԵՐԱՍՐԱՀ", "GALERIE"),
"Age rating": ("Clasificación por edad", "年齢区分", "年龄分级", "이용 등급", "Clasificare de vârstă", "Yaş derecelendirmesi", "Տարիքային վարկանիշ", "Altersfreigabe"),
"←  Store": ("←  Tienda", "←  ストア", "←  商店", "←  스토어", "←  Magazin", "←  Mağaza", "←  Խանութ", "←  Store"),
"‹  Store": ("‹  Tienda", "‹  ストア", "‹  商店", "‹  스토어", "‹  Magazin", "‹  Mağaza", "‹  Խանութ", "‹  Store"),
"FRONT COVER": ("PORTADA", "表紙", "封面", "앞표지", "COPERTA FAȚĂ", "ÖN KAPAK", "ԱՌՋԵՎԻ ՇԱՊԻԿ", "VORDERSEITE"),
"BACK COVER": ("CONTRAPORTADA", "裏表紙", "封底", "뒤표지", "COPERTA SPATE", "ARKA KAPAK", "ՀԵՏԵՎԻ ՇԱՊԻԿ", "RÜCKSEITE"),
"Update available": ("Actualización disponible", "更新があります", "有可用更新", "업데이트 사용 가능", "Actualizare disponibilă", "Güncelleme mevcut", "Հասանելի է թարմացում", "Update verfügbar"),
"UPDATE AVAILABLE": ("ACTUALIZACIÓN DISPONIBLE", "更新があります", "有可用更新", "업데이트 사용 가능", "ACTUALIZARE DISPONIBILĂ", "GÜNCELLEME MEVCUT", "ՀԱՍԱՆԵԼԻ Է ԹԱՐՄԱՑՈՒՄ", "UPDATE VERFÜGBAR"),
"WHAT'S NEW": ("NOVEDADES", "更新内容", "更新内容", "새로운 기능", "NOUTĂȚI", "YENİLİKLER", "ԻՆՉ ԿԱ ՆՈՐ", "NEUIGKEITEN"),
"Update now": ("Actualizar ahora", "今すぐ更新", "立即更新", "지금 업데이트", "Actualizează acum", "Şimdi güncelle", "Թարմացնել հիմա", "Jetzt aktualisieren"),
"Later": ("Más tarde", "後で", "稍后", "나중에", "Mai târziu", "Daha sonra", "Ավելի ուշ", "Später"),
"Restart to update": ("Reiniciar para actualizar", "再起動して更新", "重启以更新", "다시 시작하여 업데이트", "Repornește pentru actualizare", "Güncellemek için yeniden başlat", "Վերագործարկել՝ թարմացնելու համար", "Neu starten zum Aktualisieren"),
"Try again": ("Reintentar", "再試行", "重试", "다시 시도", "Încearcă din nou", "Tekrar dene", "Կրկին փորձել", "Erneut versuchen"),
"Cancel": ("Cancelar", "キャンセル", "取消", "취소", "Anulează", "İptal", "Չեղարկել", "Abbrechen"),
"Pause": ("Pausa", "一時停止", "暂停", "일시 중지", "Pauză", "Duraklat", "Դադար", "Pause"),
"Resume": ("Reanudar", "再開", "继续", "재개", "Reia", "Devam et", "Շարունակել", "Fortsetzen"),
"QUEUED": ("EN COLA", "待機中", "排队中", "대기 중", "ÎN AȘTEPTARE", "SIRADA", "ՀԵՐԹՈՒՄ", "IN WARTESCHLANGE"),
"Downloading…": ("Descargando…", "ダウンロード中…", "正在下载…", "다운로드 중…", "Se descarcă…", "İndiriliyor…", "Ներբեռնվում է…", "Wird heruntergeladen…"),
"Uninstall": ("Desinstalar", "アンインストール", "卸载", "제거", "Dezinstalează", "Kaldır", "Ապատեղադրել", "Deinstallieren"),
"Get Portable": ("Obtener portable", "ポータブル版を入手", "获取便携版", "포터블 받기", "Obține versiunea portabilă", "Taşınabilir sürümü al", "Ստանալ շարժական տարբերակը", "Portable holen"),
"Open install folder": ("Abrir carpeta de instalación", "インストールフォルダーを開く", "打开安装文件夹", "설치 폴더 열기", "Deschide folderul de instalare", "Yükleme klasörünü aç", "Բացել տեղադրման պանակը", "Installationsordner öffnen"),
"View in store": ("Ver en la tienda", "ストアで見る", "在商店中查看", "스토어에서 보기", "Vezi în magazin", "Mağazada gör", "Դիտել խանութում", "Im Store ansehen"),
"Store page": ("Página de la tienda", "ストアページ", "商店页面", "스토어 페이지", "Pagina din magazin", "Mağaza sayfası", "Խանութի էջ", "Store-Seite"),
"Update all": ("Actualizar todo", "すべて更新", "全部更新", "모두 업데이트", "Actualizează tot", "Tümünü güncelle", "Թարմացնել բոլորը", "Alle aktualisieren"),
"Check for updates": ("Buscar actualizaciones", "更新を確認", "检查更新", "업데이트 확인", "Caută actualizări", "Güncellemeleri denetle", "Ստուգել թարմացումները", "Nach Updates suchen"),
"You have the latest version.": ("Tienes la última versión.", "最新バージョンです。", "你已是最新版本。", "최신 버전입니다.", "Ai cea mai recentă versiune.", "En son sürüme sahipsiniz.", "Դուք ունեք վերջին տարբերակը։", "Du hast die neueste Version."),
"✔  All games and apps are up to date": ("✔  Todos los juegos y apps están actualizados", "✔  すべてのゲームとアプリは最新です", "✔  所有游戏和应用均为最新", "✔  모든 게임과 앱이 최신 상태입니다", "✔  Toate jocurile și aplicațiile sunt actualizate", "✔  Tüm oyunlar ve uygulamalar güncel", "✔  Բոլոր խաղերն ու հավելվածները թարմացված են", "✔  Alle Spiele und Apps sind aktuell"),
"Save settings": ("Guardar ajustes", "設定を保存", "保存设置", "설정 저장", "Salvează setările", "Ayarları kaydet", "Պահպանել կարգավորումները", "Einstellungen speichern"),
"SAVE": ("GUARDAR", "保存", "保存", "저장", "SALVEAZĂ", "KAYDET", "ՊԱՀՊԱՆԵԼ", "SPEICHERN"),
"Launch HYPERION DIGITAL EX when Windows starts": ("Iniciar HYPERION DIGITAL EX al arrancar Windows", "Windows 起動時に HYPERION DIGITAL EX を起動", "Windows 启动时启动 HYPERION DIGITAL EX", "Windows 시작 시 HYPERION DIGITAL EX 실행", "Pornește HYPERION DIGITAL EX la pornirea Windows", "Windows başladığında HYPERION DIGITAL EX'i başlat", "Գործարկել HYPERION DIGITAL EX-ը Windows-ի մեկնարկին", "HYPERION DIGITAL EX beim Windows-Start starten"),
"Sync catalog && scan for installed apps": ("Sincronizar catálogo y buscar apps instaladas", "カタログを同期してインストール済みアプリをスキャン", "同步目录并扫描已安装的应用", "카탈로그 동기화 및 설치된 앱 검사", "Sincronizează catalogul și caută aplicațiile instalate", "Kataloğu eşitle ve yüklü uygulamaları tara", "Համաժամեցնել կատալոգը և սկանավորել տեղադրված հավելվածները", "Katalog synchronisieren && installierte Apps suchen"),
"Browse…": ("Examinar…", "参照…", "浏览…", "찾아보기…", "Răsfoiește…", "Gözat…", "Ընտրել…", "Durchsuchen…"),
"Choose picture": ("Elegir imagen", "画像を選択", "选择图片", "사진 선택", "Alege imaginea", "Resim seç", "Ընտրել նկար", "Bild auswählen"),
"BIO (OPTIONAL)": ("BIO (OPCIONAL)", "自己紹介 (任意)", "简介 (可选)", "소개 (선택)", "BIO (OPȚIONAL)", "BİYOGRAFİ (İSTEĞE BAĞLI)", "ԿԵՆՍԱԳՐՈՒԹՅՈՒՆ (ԸՍՏ ՑԱՆԿՈՒԹՅԱՆ)", "BIO (OPTIONAL)"),
"GAMES INSTALLED": ("JUEGOS INSTALADOS", "インストール済みゲーム", "已安装游戏", "설치된 게임", "JOCURI INSTALATE", "YÜKLÜ OYUNLAR", "ՏԵՂԱԴՐՎԱԾ ԽԱՂԵՐ", "INSTALLIERTE SPIELE"),
"APPS & GAMES INSTALLED": ("APPS Y JUEGOS INSTALADOS", "インストール済みアプリとゲーム", "已安装的应用和游戏", "설치된 앱 및 게임", "APLICAȚII ȘI JOCURI INSTALATE", "YÜKLÜ UYGULAMALAR VE OYUNLAR", "ՏԵՂԱԴՐՎԱԾ ՀԱՎԵԼՎԱԾՆԵՐ ԵՎ ԽԱՂԵՐ", "INSTALLIERTE APPS & SPIELE"),
"TOTAL PLAY TIME": ("TIEMPO TOTAL DE JUEGO", "合計プレイ時間", "总游戏时间", "총 플레이 시간", "TIMP TOTAL DE JOC", "TOPLAM OYUN SÜRESİ", "ԽԱՂԻ ԸՆԴՀԱՆՈՒՐ ԺԱՄԱՆԱԿ", "GESAMTSPIELZEIT"),
"YOUR GAMES & APPS": ("TUS JUEGOS Y APPS", "あなたのゲームとアプリ", "你的游戏和应用", "내 게임 및 앱", "JOCURILE ȘI APLICAȚIILE TALE", "OYUNLARIN VE UYGULAMALARIN", "ՁԵՐ ԽԱՂԵՐՆ ՈՒ ՀԱՎԵԼՎԱԾՆԵՐԸ", "DEINE SPIELE & APPS"),
"LANGUAGE": ("IDIOMA", "言語", "语言", "언어", "LIMBĂ", "DİL", "ԼԵԶՈՒ", "SPRACHE"),
"Language": ("Idioma", "言語", "语言", "언어", "Limbă", "Dil", "Լեզու", "Sprache"),
"IN-GAME OVERLAY": ("SUPERPOSICIÓN EN EL JUEGO", "ゲーム内オーバーレイ", "游戏内叠加层", "게임 내 오버레이", "SUPRAPUNERE ÎN JOC", "OYUN İÇİ KAPLAMA", "ԽԱՂԻ ՆԵՐՍՈՒՄ ՕՎԵՐԼԵՅ", "IN-GAME-OVERLAY"),
"Open EX CREATOR STUDIO": ("Abrir EX CREATOR STUDIO", "EX CREATOR STUDIO を開く", "打开 EX CREATOR STUDIO", "EX CREATOR STUDIO 열기", "Deschide EX CREATOR STUDIO", "EX CREATOR STUDIO'yu aç", "Բացել EX CREATOR STUDIO-ն", "EX CREATOR STUDIO öffnen"),
"Get EX CREATOR STUDIO": ("Obtener EX CREATOR STUDIO", "EX CREATOR STUDIO を入手", "获取 EX CREATOR STUDIO", "EX CREATOR STUDIO 받기", "Obține EX CREATOR STUDIO", "EX CREATOR STUDIO'yu edin", "Ստանալ EX CREATOR STUDIO-ն", "EX CREATOR STUDIO holen"),
"Recording from this overlay needs an EX CREATOR STUDIO update. Open EX CREATOR STUDIO and record with Ctrl+Shift+R.": ("Grabar desde esta superposición requiere una actualización de EX CREATOR STUDIO. Abre EX CREATOR STUDIO y graba con Ctrl+Shift+R.", "このオーバーレイからの録画には EX CREATOR STUDIO の更新が必要です。EX CREATOR STUDIO を開いて Ctrl+Shift+R で録画してください。", "从此叠加层录制需要更新 EX CREATOR STUDIO。请打开 EX CREATOR STUDIO 并使用 Ctrl+Shift+R 录制。", "이 오버레이에서 녹화하려면 EX CREATOR STUDIO 업데이트가 필요합니다. EX CREATOR STUDIO를 열고 Ctrl+Shift+R로 녹화하세요.", "Înregistrarea din această suprapunere necesită o actualizare EX CREATOR STUDIO. Deschide EX CREATOR STUDIO și înregistrează cu Ctrl+Shift+R.", "Bu kaplamadan kayıt için EX CREATOR STUDIO güncellemesi gerekir. EX CREATOR STUDIO'yu aç ve Ctrl+Shift+R ile kaydet.", "Այս օվերլեյից ձայնագրելու համար անհրաժեշտ է EX CREATOR STUDIO-ի թարմացում։ Բացեք EX CREATOR STUDIO-ն և ձայնագրեք Ctrl+Shift+R-ով։", "Aufnehmen aus diesem Overlay erfordert ein EX CREATOR STUDIO-Update. Öffne EX CREATOR STUDIO und nimm mit Ctrl+Shift+R auf."),
"EX CREATOR STUDIO is not installed.": ("EX CREATOR STUDIO no está instalado.", "EX CREATOR STUDIO はインストールされていません。", "EX CREATOR STUDIO 未安装。", "EX CREATOR STUDIO가 설치되어 있지 않습니다.", "EX CREATOR STUDIO nu este instalat.", "EX CREATOR STUDIO yüklü değil.", "EX CREATOR STUDIO-ն տեղադրված չէ։", "EX CREATOR STUDIO ist nicht installiert."),
"Open recordings": ("Abrir grabaciones", "録画を開く", "打开录制内容", "녹화 파일 열기", "Deschide înregistrările", "Kayıtları aç", "Բացել ձայնագրությունները", "Aufnahmen öffnen"),
"Close": ("Cerrar", "閉じる", "关闭", "닫기", "Închide", "Kapat", "Փակել", "Schließen"),
"Esc opens and closes this overlay": ("Esc abre y cierra esta superposición", "Esc でこのオーバーレイを開閉します", "按 Esc 打开和关闭此叠加层", "Esc로 이 오버레이를 열고 닫습니다", "Esc deschide și închide această suprapunere", "Esc bu kaplamayı açar ve kapatır", "Esc-ը բացում և փակում է այս օվերլեյը", "Esc öffnet und schließt dieses Overlay"),
"RECORD": ("GRABAR", "録画", "录制", "녹화", "ÎNREGISTREAZĂ", "KAYDET", "ՁԱՅՆԱԳՐԵԼ", "AUFNEHMEN"),
"STOP RECORDING": ("DETENER GRABACIÓN", "録画を停止", "停止录制", "녹화 중지", "OPREȘTE ÎNREGISTRAREA", "KAYDI DURDUR", "ԴԱԴԱՐԵՑՆԵԼ ՁԱՅՆԱԳՐՈՒԹՅՈՒՆԸ", "AUFNAHME STOPPEN"),
"Update EX CREATOR STUDIO": ("Actualizar EX CREATOR STUDIO", "EX CREATOR STUDIO を更新", "更新 EX CREATOR STUDIO", "EX CREATOR STUDIO 업데이트", "Actualizează EX CREATOR STUDIO", "EX CREATOR STUDIO'yu güncelle", "Թարմացնել EX CREATOR STUDIO-ն", "EX CREATOR STUDIO aktualisieren"),
"Recording with EX CREATOR STUDIO": ("Grabando con EX CREATOR STUDIO", "EX CREATOR STUDIO で録画中", "正在用 EX CREATOR STUDIO 录制", "EX CREATOR STUDIO로 녹화 중", "Se înregistrează cu EX CREATOR STUDIO", "EX CREATOR STUDIO ile kaydediliyor", "Ձայնագրվում է EX CREATOR STUDIO-ով", "Aufnahme mit EX CREATOR STUDIO"),
"Screen recording with EX CREATOR STUDIO": ("Grabación de pantalla con EX CREATOR STUDIO", "EX CREATOR STUDIO で画面録画", "使用 EX CREATOR STUDIO 进行屏幕录制", "EX CREATOR STUDIO로 화면 녹화", "Înregistrare de ecran cu EX CREATOR STUDIO", "EX CREATOR STUDIO ile ekran kaydı", "Էկրանի ձայնագրում EX CREATOR STUDIO-ով", "Bildschirmaufnahme mit EX CREATOR STUDIO"),
"Recording from this overlay needs EX CREATOR STUDIO 1.6.4 or newer.": ("Grabar desde esta superposición requiere EX CREATOR STUDIO 1.6.4 o posterior.", "このオーバーレイからの録画には EX CREATOR STUDIO 1.6.4 以降が必要です。", "从此叠加层录制需要 EX CREATOR STUDIO 1.6.4 或更高版本。", "이 오버레이에서 녹화하려면 EX CREATOR STUDIO 1.6.4 이상이 필요합니다.", "Înregistrarea din această suprapunere necesită EX CREATOR STUDIO 1.6.4 sau mai nou.", "Bu kaplamadan kayıt için EX CREATOR STUDIO 1.6.4 veya yenisi gerekir.", "Այս օվերլեյից ձայնագրելու համար անհրաժեշտ է EX CREATOR STUDIO 1.6.4 կամ ավելի նոր տարբերակ։", "Aufnehmen aus diesem Overlay erfordert EX CREATOR STUDIO 1.6.4 oder neuer."),
}
_IDX = {c: i for i, (c, _n) in enumerate(LANGS)}

# formatted strings: English regex -> translated template per language (same group order)
import re
PATTERNS = [
 (r"^UPDATES \((\d+)\)$", "UPDATES", lambda m, t: "%s (%s)" % (t, m.group(1))),
 (r"^DOWNLOADS \((\d+)\)$", "DOWNLOADS", lambda m, t: "%s (%s)" % (t, m.group(1))),
 (r"^You have v(.+?)\.\s+(.*)$", None, None),
]


def set_language(code):
    global CURRENT
    CURRENT = code if code in _IDX else "en"


def word(s, lang=None):
    lang = lang or CURRENT
    row = T.get(s)
    if not row or lang == "en":
        return s
    return row[_IDX[lang] - 1] or s


_PH = [
 (re.compile(r"^HYPERION UPDATER  ·  (.+?) to download \((\d+) of (\d+) files changed\)$"), {"es": "HYPERION UPDATER  ·  %s para descargar (%s de %s archivos cambiados)", "ja": "HYPERION UPDATER  ·  ダウンロード %s (%s/%s ファイルが変更)", "zh": "HYPERION UPDATER  ·  需下载 %s (%s/%s 个文件已更改)", "ko": "HYPERION UPDATER  ·  다운로드 %s (%s/%s개 파일 변경)", "ro": "HYPERION UPDATER  ·  %s de descărcat (%s din %s fișiere modificate)", "tr": "HYPERION UPDATER  ·  indirilecek %s (%s/%s dosya değişti)", "hy": "HYPERION UPDATER  ·  ներբեռնման ենթակա %s (%s/%s ֆայլ փոխված)", "de": "HYPERION UPDATER  ·  %s Download (%s von %s Dateien geändert)"}),
 (re.compile(r"^(UPDATES|DOWNLOADS) \((\d+)\)$"), {c: "%s (%s)" for c in ("es", "ja", "zh", "ko", "ro", "tr", "hy", "de")}),
 (re.compile(r"^✔ In library  ·  v(.+?)  ⬆ UPDATE$"), {"es": "✔ En la biblioteca  ·  v%s  ⬆ ACTUALIZAR", "ja": "✔ ライブラリに追加済み  ·  v%s  ⬆ 更新", "zh": "✔ 已在库中  ·  v%s  ⬆ 更新", "ko": "✔ 라이브러리에 있음  ·  v%s  ⬆ 업데이트", "ro": "✔ În bibliotecă  ·  v%s  ⬆ ACTUALIZARE", "tr": "✔ Kitaplıkta  ·  v%s  ⬆ GÜNCELLE", "hy": "✔ Գրադարանում  ·  v%s  ⬆ ԹԱՐՄԱՑՈՒՄ", "de": "✔ In der Bibliothek  ·  v%s  ⬆ UPDATE"}),
 (re.compile(r"^You have v(.+?)\.\s+(.*)$"), {"es": "Tienes la v%s.   %s", "ja": "現在のバージョンは v%s です。   %s", "zh": "你当前是 v%s。   %s", "ko": "현재 v%s입니다.   %s", "ro": "Ai versiunea v%s.   %s", "tr": "Sürümünüz v%s.   %s", "hy": "Դուք ունեք v%s։   %s", "de": "Du hast v%s.   %s"}),
 (re.compile(r"^WHAT'S NEW IN (.+)$"), {"es": "NOVEDADES DE %s", "ja": "%s の更新内容", "zh": "%s 的更新内容", "ko": "%s의 새로운 기능", "ro": "NOUTĂȚI ÎN %s", "tr": "%s SÜRÜMÜNDEKİ YENİLİKLER", "hy": "ԻՆՉ ԿԱ ՆՈՐ %s-ՈՒՄ", "de": "NEUIGKEITEN IN %s"}),
 (re.compile(r"^Free  ·  (.+) download  ·  Version (.+)  ·  installs with EX CONNECT$"), {"es": "Gratis  ·  descarga de %s  ·  Versión %s  ·  se instala con EX CONNECT", "ja": "無料  ·  ダウンロード %s  ·  バージョン %s  ·  EX CONNECT でインストール", "zh": "免费  ·  下载 %s  ·  版本 %s  ·  通过 EX CONNECT 安装", "ko": "무료  ·  다운로드 %s  ·  버전 %s  ·  EX CONNECT로 설치", "ro": "Gratuit  ·  descărcare %s  ·  Versiunea %s  ·  se instalează cu EX CONNECT", "tr": "Ücretsiz  ·  %s indirme  ·  Sürüm %s  ·  EX CONNECT ile yüklenir", "hy": "Անվճար  ·  ներբեռնում %s  ·  Տարբերակ %s  ·  տեղադրվում է EX CONNECT-ով", "de": "Kostenlos  ·  %s Download  ·  Version %s  ·  Installation mit EX CONNECT"}),
 (re.compile(r"^Free  ·  (.+)$"), {"es": "Gratis  ·  %s", "ja": "無料  ·  %s", "zh": "免费  ·  %s", "ko": "무료  ·  %s", "ro": "Gratuit  ·  %s", "tr": "Ücretsiz  ·  %s", "hy": "Անվճար  ·  %s", "de": "Kostenlos  ·  %s"}),
 (re.compile(r"^✔ In library  ·  v(.+)$"), {"es": "✔ En la biblioteca  ·  v%s", "ja": "✔ ライブラリに追加済み  ·  v%s", "zh": "✔ 已在库中  ·  v%s", "ko": "✔ 라이브러리에 있음  ·  v%s", "ro": "✔ În bibliotecă  ·  v%s", "tr": "✔ Kitaplıkta  ·  v%s", "hy": "✔ Գրադարանում  ·  v%s", "de": "✔ In der Bibliothek  ·  v%s"}),
 (re.compile(r"^⬆ Update to v(.+)$"), {"es": "⬆ Actualizar a v%s", "ja": "⬆ v%s に更新", "zh": "⬆ 更新到 v%s", "ko": "⬆ v%s(으)로 업데이트", "ro": "⬆ Actualizează la v%s", "tr": "⬆ v%s sürümüne güncelle", "hy": "⬆ Թարմացնել մինչև v%s", "de": "⬆ Auf v%s aktualisieren"}),
 (re.compile(r"^▶ Playing now$"), {"es": "▶ Jugando ahora", "ja": "▶ プレイ中", "zh": "▶ 正在运行", "ko": "▶ 플레이 중", "ro": "▶ În joc acum", "tr": "▶ Şimdi oynanıyor", "hy": "▶ Այժմ խաղում է", "de": "▶ Wird gerade gespielt"}),
 (re.compile(r"^LATEST VERSION  v(.+?)  ·  (.+)$"), {"es": "ÚLTIMA VERSIÓN  v%s  ·  %s", "ja": "最新バージョン  v%s  ·  %s", "zh": "最新版本  v%s  ·  %s", "ko": "최신 버전  v%s  ·  %s", "ro": "ULTIMA VERSIUNE  v%s  ·  %s", "tr": "SON SÜRÜM  v%s  ·  %s", "hy": "ՎԵՐՋԻՆ ՏԱՐԲԵՐԱԿ  v%s  ·  %s", "de": "NEUESTE VERSION  v%s  ·  %s"}),
 (re.compile(r"^Member since (.+)$"), {"es": "Miembro desde %s", "ja": "%s から利用", "zh": "注册于 %s", "ko": "%s부터 회원", "ro": "Membru din %s", "tr": "%s tarihinden beri üye", "hy": "Անդամ է %s-ից", "de": "Mitglied seit %s"}),
 (re.compile(r"^GET PORTABLE  v(.+)$"), {"es": "OBTENER PORTABLE  v%s", "ja": "ポータブル版を入手  v%s", "zh": "获取便携版  v%s", "ko": "포터블 받기  v%s", "ro": "OBȚINE VERSIUNEA PORTABILĂ  v%s", "tr": "TAŞINABİLİR SÜRÜMÜ AL  v%s", "hy": "ՍՏԱՆԱԼ ՇԱՐԺԱԿԱՆ ՏԱՐԲԵՐԱԿԸ  v%s", "de": "PORTABLE HOLEN  v%s"}),
 (re.compile(r"^⬆  UPDATE ALL \((\d+)\)$"), {"es": "⬆  ACTUALIZAR TODO (%s)", "ja": "⬆  すべて更新 (%s)", "zh": "⬆  全部更新 (%s)", "ko": "⬆  모두 업데이트 (%s)", "ro": "⬆  ACTUALIZEAZĂ TOT (%s)", "tr": "⬆  TÜMÜNÜ GÜNCELLE (%s)", "hy": "⬆  ԹԱՐՄԱՑՆԵԼ ԲՈԼՈՐԸ (%s)", "de": "⬆  ALLE AKTUALISIEREN (%s)"}),
 (re.compile(r"^⬆  UPDATE TO (.+)$"), {"es": "⬆  ACTUALIZAR A %s", "ja": "⬆  %s に更新", "zh": "⬆  更新到 %s", "ko": "⬆  %s(으)로 업데이트", "ro": "⬆  ACTUALIZEAZĂ LA %s", "tr": "⬆  %s SÜRÜMÜNE GÜNCELLE", "hy": "⬆  ԹԱՐՄԱՑՆԵԼ ՄԻՆՉԵՎ %s", "de": "⬆  AUF %s AKTUALISIEREN"}),
 (re.compile(r"^(.+)  CONTENT NOTICE$"), {"es": "%s  AVISO DE CONTENIDO", "ja": "%s  コンテンツに関する注意", "zh": "%s  内容提示", "ko": "%s  콘텐츠 안내", "ro": "%s  NOTĂ DESPRE CONȚINUT", "tr": "%s  İÇERİK BİLGİSİ", "hy": "%s  ԲՈՎԱՆԴԱԿՈՒԹՅԱՆ ԾԱՆՈՒՑՈՒՄ", "de": "%s  INHALTSHINWEIS"}),
 (re.compile(r"^HYPERION UPDATER: version (.+) is available\. ?(.*)$"), {"es": "HYPERION UPDATER: la versión %s está disponible. %s", "ja": "HYPERION UPDATER: バージョン %s が利用できます。%s", "zh": "HYPERION UPDATER: 版本 %s 可用。%s", "ko": "HYPERION UPDATER: 버전 %s을(를) 사용할 수 있습니다. %s", "ro": "HYPERION UPDATER: versiunea %s este disponibilă. %s", "tr": "HYPERION UPDATER: %s sürümü mevcut. %s", "hy": "HYPERION UPDATER: հասանելի է %s տարբերակը։ %s", "de": "HYPERION UPDATER: Version %s ist verfügbar. %s"}),
 (re.compile(r"^●  EX CONNECT  ·  (.+)$"), {"es": "●  EX CONNECT  ·  %s", "ja": "●  EX CONNECT  ·  %s", "zh": "●  EX CONNECT  ·  %s", "ko": "●  EX CONNECT  ·  %s", "ro": "●  EX CONNECT  ·  %s", "tr": "●  EX CONNECT  ·  %s", "hy": "●  EX CONNECT  ·  %s", "de": "●  EX CONNECT  ·  %s"}),
 (re.compile(r"^Play (.+)$"), {"es": "Jugar %s", "ja": "%s をプレイ", "zh": "开始 %s", "ko": "%s 플레이", "ro": "Joacă %s", "tr": "%s oyna", "hy": "Խաղալ %s", "de": "%s spielen"}),
 (re.compile(r"^Get (.+)$"), {"es": "Obtener %s", "ja": "%s を入手", "zh": "获取 %s", "ko": "%s 받기", "ro": "Obține %s", "tr": "%s edin", "hy": "Ստանալ %s", "de": "%s holen"}),
]


PARTS = {
 "Full download": {"es": "Descarga completa", "ja": "フルダウンロード", "zh": "完整下载", "ko": "전체 다운로드", "ro": "Descărcare completă", "tr": "Tam indirme", "hy": "Ամբողջական ներբեռնում", "de": "Vollständiger Download"},
 "size unknown": {"es": "tamaño desconocido", "ja": "サイズ不明", "zh": "大小未知", "ko": "크기 알 수 없음", "ro": "dimensiune necunoscută", "tr": "boyut bilinmiyor", "hy": "չափն անհայտ է", "de": "Größe unbekannt"},
 "Small update download": {"es": "Descarga de actualización pequeña", "ja": "小さな更新のダウンロード", "zh": "小型更新下载", "ko": "소규모 업데이트 다운로드", "ro": "Descărcare mică de actualizare", "tr": "Küçük güncelleme indirmesi", "hy": "Փոքր թարմացման ներբեռնում", "de": "Kleiner Update-Download"},
}


def tr(s):
    if CURRENT == "en" or not isinstance(s, str) or not s:
        return s
    for en, tb in PARTS.items():
        if en in s and CURRENT in tb:
            s = s.replace(en, tb[CURRENT])
    if s in T:
        return word(s)
    for rx, table in _PH:
        m = rx.match(s)
        if m and CURRENT in table:
            groups = [word(g) if g in T else g for g in m.groups()]
            try:
                return table[CURRENT] % tuple(groups)
            except Exception:
                return s
    return s


def font_stack(lang=None):
    return FONTS.get(lang or CURRENT, DEFAULT_FONTS)
