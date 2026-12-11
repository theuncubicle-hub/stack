"""ASCENT 1.0 App Store text: English plus 10 languages. Imported by ci/store_listing.py."""

NAME = "ASCENT: Stack to Space"
PROMO = "The Stack to Space Challenge runs Dec 22 – Jan 21. One tap to drop, stack perfectly and build your tower all the way to space."

DESC_EN = """Tap to drop. Stack it perfectly. Build your tower from the city streets to the edge of space.

ASCENT is a one-tap tower stacking game. A new floor slides back and forth above your tower: tap to drop it. Whatever hangs over the edge gets sliced off, so every miss makes your tower thinner. Land it perfectly and keep the streak going to grow your floors back, light up the tower and go gold.

Every 25 floors the sky changes and a new twist arrives:
• City: learn the timing
• Clouds: the wind picks up
• Stratosphere: blocks get sneaky and reverse
• Orbit: welcome to space
• Deep Space: few get this far
• And something waits at floor 150…

FEATURES
• Truly one-touch: easy to learn, hard to master
• Perfect-drop streaks, combo rewards and gold towers
• Unlock 5 building styles: Brick, Glass, Ice, Neon and Gold
• Game Center leaderboard: Highest Towers
• Share your tower and challenge your friends
• Quick runs that fit any break
• Plays on iPhone and iPad

ASCENT is free to play with ads. A one-time Remove Ads purchase removes the banner and between-run ads."""

EN = {"name": NAME, "subtitle": "One Tap Tower Building Game",
      "keywords": "tower,block,builder,stacker,blocks,skyscraper,building,arcade,casual,perfect,drop,tap,city,sky,hard",
      "promotionalText": PROMO, "description": DESC_EN}


def d(intro, how, feats, ads, note):
    return "\n\n".join([intro, how, feats, ads, note])


LOCALES = {
    "en-US": EN, "en-GB": EN, "en-AU": EN, "en-CA": EN,
    "es-MX": {
        "name": "ASCENT: Torre al Espacio",
        "subtitle": "Apila bloques con un toque",
        "keywords": "torre,apilar,bloques,edificio,construir,rascacielos,arcade,casual,dificil,tap,ciudad,cielo,juegos",
        "promotionalText": "El reto Stack to Space va del 22 de dic. al 21 de ene. Un toque para soltar, apila perfecto y lleva tu torre hasta el espacio.",
        "description": d(
            "Toca para soltar. Apila perfecto. Construye tu torre desde la ciudad hasta el espacio.",
            "Un piso nuevo se mueve sobre tu torre: toca para soltarlo. Lo que sobresale se corta, así que cada error hace tu torre más angosta. Encadena caídas PERFECT para recuperar tamaño y conseguir una torre de oro. Cada 25 pisos cambia el cielo y llega un reto nuevo: nubes y viento, estratosfera, órbita y el espacio profundo.",
            "• Se juega con un solo toque\n• Rachas PERFECT y torres de oro\n• 5 estilos de edificio para desbloquear\n• Tabla de líderes de Game Center\n• Comparte tu torre y reta a tus amigos\n• Para iPhone y iPad",
            "ASCENT es gratis con anuncios. Una compra única quita los anuncios de banner y entre partidas.",
            "El texto del juego está en inglés."),
    },
    "es-ES": None,  # filled from es-MX below
    "pt-BR": {
        "name": "ASCENT: Torre até o Espaço",
        "subtitle": "Empilhe blocos com um toque",
        "keywords": "torre,empilhar,blocos,predio,construir,arranha-ceu,arcade,casual,dificil,toque,cidade,ceu,jogos",
        "promotionalText": "O desafio Stack to Space vai de 22 de dez. a 21 de jan. Um toque para soltar, empilhe perfeito e leve sua torre até o espaço.",
        "description": d(
            "Toque para soltar. Empilhe perfeito. Construa sua torre da cidade até o espaço.",
            "Um novo andar desliza sobre a sua torre: toque para soltá-lo. O que passar da borda é cortado, então cada erro deixa a torre mais fina. Encadeie quedas PERFECT para recuperar tamanho e ganhar uma torre de ouro. A cada 25 andares o céu muda e surge um desafio novo: nuvens e vento, estratosfera, órbita e espaço profundo.",
            "• Jogue com um toque só\n• Sequências PERFECT e torres de ouro\n• 5 estilos de prédio para desbloquear\n• Ranking do Game Center\n• Compartilhe sua torre e desafie amigos\n• Para iPhone e iPad",
            "ASCENT é grátis com anúncios. Uma compra única remove os anúncios de banner e entre partidas.",
            "O texto do jogo está em inglês."),
    },
    "fr-FR": {
        "name": "ASCENT : Tour vers l'Espace",
        "subtitle": "Empile les blocs d'un tap",
        "keywords": "tour,empiler,blocs,immeuble,construire,gratte-ciel,arcade,casual,difficile,tap,ville,ciel,jeux",
        "promotionalText": "Le défi Stack to Space a lieu du 22 déc. au 21 janv. Un tap pour lâcher, empile parfaitement et monte ta tour jusqu'à l'espace.",
        "description": d(
            "Tape pour lâcher. Empile parfaitement. Construis ta tour de la ville jusqu'à l'espace.",
            "Un nouvel étage glisse au-dessus de ta tour : tape pour le lâcher. Ce qui dépasse est coupé, donc chaque erreur affine ta tour. Enchaîne les PERFECT pour regagner de la largeur et obtenir une tour en or. Tous les 25 étages, le ciel change et un nouveau défi arrive : nuages et vent, stratosphère, orbite et espace lointain.",
            "• Un seul doigt suffit\n• Séries PERFECT et tours en or\n• 5 styles d'immeuble à débloquer\n• Classement Game Center\n• Partage ta tour et défie tes amis\n• Sur iPhone et iPad",
            "ASCENT est gratuit avec publicités. Un achat unique supprime la bannière et les publicités entre les parties.",
            "Le texte du jeu est en anglais."),
    },
    "de-DE": {
        "name": "ASCENT: Turm ins All",
        "subtitle": "Blöcke stapeln mit einem Tipp",
        "keywords": "turm,stapeln,blöcke,hochhaus,bauen,wolkenkratzer,arcade,casual,schwer,tippen,stadt,himmel,spiele",
        "promotionalText": "Die Stack to Space Challenge läuft vom 22. Dez. bis 21. Jan. Ein Tipp zum Fallenlassen: Stapel perfekt und bau deinen Turm bis ins All.",
        "description": d(
            "Tippen zum Fallenlassen. Perfekt stapeln. Bau deinen Turm von der Stadt bis ins All.",
            "Ein neues Stockwerk gleitet über deinem Turm hin und her: Tippe, um es fallen zu lassen. Was übersteht, wird abgeschnitten, also wird dein Turm mit jedem Fehler schmaler. Reihe PERFECT-Treffer aneinander, um wieder breiter zu werden und einen goldenen Turm zu bauen. Alle 25 Stockwerke ändert sich der Himmel und eine neue Herausforderung kommt: Wolken und Wind, Stratosphäre, Orbit und tiefer Weltraum.",
            "• Mit nur einem Finger spielbar\n• PERFECT-Serien und goldene Türme\n• 5 Gebäudestile zum Freischalten\n• Game Center-Bestenliste\n• Teile deinen Turm und fordere Freunde heraus\n• Für iPhone und iPad",
            "ASCENT ist kostenlos mit Werbung. Ein einmaliger Kauf entfernt Banner und Werbung zwischen den Runden.",
            "Der Spieltext ist auf Englisch."),
    },
    "it": {
        "name": "ASCENT: Torre nello Spazio",
        "subtitle": "Impila blocchi con un tocco",
        "keywords": "torre,impilare,blocchi,palazzo,costruire,grattacielo,arcade,casual,difficile,tocco,città,cielo,gioco",
        "promotionalText": "La sfida Stack to Space va dal 22 dic. al 21 gen. Un tocco per lasciare cadere, impila alla perfezione e porta la torre nello spazio.",
        "description": d(
            "Tocca per lasciare cadere. Impila alla perfezione. Costruisci la tua torre dalla città fino allo spazio.",
            "Un nuovo piano scorre sopra la tua torre: tocca per farlo cadere. Ciò che sporge viene tagliato, quindi ogni errore rende la torre più sottile. Concatena i PERFECT per recuperare larghezza e ottenere una torre d'oro. Ogni 25 piani il cielo cambia e arriva una nuova sfida: nuvole e vento, stratosfera, orbita e spazio profondo.",
            "• Si gioca con un solo tocco\n• Serie PERFECT e torri d'oro\n• 5 stili di palazzo da sbloccare\n• Classifica di Game Center\n• Condividi la tua torre e sfida gli amici\n• Per iPhone e iPad",
            "ASCENT è gratis con pubblicità. Un acquisto unico rimuove il banner e la pubblicità tra le partite.",
            "Il testo del gioco è in inglese."),
    },
    "ja": {
        "name": "ASCENT：宇宙までタワー積み",
        "subtitle": "ワンタップでビルを積み上げよう",
        "keywords": "タワー,積み上げ,ブロック,ビル,建物,高層ビル,アーケード,カジュアル,難しい,タップ,街,空,ゲーム,暇つぶし",
        "promotionalText": "Stack to Spaceチャレンジは12月22日〜1月21日。タップで落として、ぴったり積んで、タワーを宇宙まで伸ばそう。",
        "description": d(
            "タップで落とす。ぴったり積む。街から宇宙の果てまでタワーを伸ばそう。",
            "タワーの上を新しいフロアが左右に動きます。タップで落としましょう。はみ出した部分は切り落とされ、ミスするたびにタワーは細くなります。PERFECTを連続で決めると幅が戻り、ゴールドタワーに。25フロアごとに空が変わり、雲と風、成層圏、軌道、深宇宙と新しい仕掛けが登場します。",
            "• ワンタップで遊べる\n• PERFECT連続とゴールドタワー\n• 5種類のビルスタイルを解放\n• Game Centerランキング\n• タワーをシェアして友だちに挑戦\n• iPhoneとiPadに対応",
            "ASCENTは広告付きの無料ゲームです。1回の購入でバナー広告とプレイ間の広告を削除できます。",
            "ゲーム内の表記は英語です。"),
    },
    "ko": {
        "name": "ASCENT: 우주까지 타워 쌓기",
        "subtitle": "한 번의 탭으로 빌딩 쌓기",
        "keywords": "타워,쌓기,블록,빌딩,건물,고층,아케이드,캐주얼,어려운,탭,도시,하늘,게임,킬링타임",
        "promotionalText": "Stack to Space 챌린지가 12월 22일부터 1월 21일까지 열립니다. 탭해서 떨어뜨리고, 완벽하게 쌓아 우주까지 올라가세요.",
        "description": d(
            "탭해서 떨어뜨리고, 완벽하게 쌓으세요. 도시에서 우주 끝까지 타워를 올리세요.",
            "새 층이 타워 위를 좌우로 움직입니다. 탭해서 떨어뜨리세요. 가장자리 밖으로 나온 부분은 잘려 나가서 실수할수록 타워가 얇아집니다. PERFECT를 연속으로 성공하면 다시 넓어지고 골드 타워가 됩니다. 25층마다 하늘이 바뀌고 구름과 바람, 성층권, 궤도, 깊은 우주가 차례로 등장합니다.",
            "• 한 손가락으로 즐기는 게임\n• PERFECT 연속과 골드 타워\n• 5가지 빌딩 스타일 잠금 해제\n• Game Center 순위표\n• 타워를 공유하고 친구에게 도전\n• iPhone과 iPad 지원",
            "ASCENT는 광고가 포함된 무료 게임입니다. 한 번 구매하면 배너 광고와 판 사이 광고가 사라집니다.",
            "게임 내 텍스트는 영어입니다."),
    },
    "zh-Hant": {
        "name": "ASCENT：疊到太空",
        "subtitle": "一鍵疊高樓的休閒遊戲",
        "keywords": "疊疊樂,高樓,方塊,堆疊,建築,摩天大樓,街機,休閒,困難,點擊,城市,天空,遊戲,蓋樓",
        "promotionalText": "Stack to Space 挑戰活動 12/22 至 1/21 登場。點一下放下，完美堆疊，把高樓蓋到太空！",
        "description": d(
            "點一下放下，完美堆疊，從城市街道一路蓋到太空邊緣。",
            "新樓層會在高樓上方左右移動，點一下就會落下。超出邊緣的部分會被切掉，每次失誤都會讓高樓變窄。連續完成 PERFECT 就能恢復寬度，打造黃金高樓。每 25 層天空就會改變，雲與風、平流層、軌道和深空帶來新挑戰。",
            "• 只要一根手指就能玩\n• PERFECT 連擊與黃金高樓\n• 解鎖 5 種建築風格\n• Game Center 排行榜\n• 分享你的高樓並挑戰朋友\n• 支援 iPhone 與 iPad",
            "ASCENT 為含廣告的免費遊戲。一次購買即可移除橫幅與每局之間的廣告。",
            "遊戲內文字為英文。"),
    },
    "tr": {
        "name": "ASCENT: Uzaya Kule",
        "subtitle": "Tek dokunuşla bina yığ",
        "keywords": "kule,yığma,blok,bina,inşaat,gökdelen,arcade,casual,zor,dokun,şehir,gökyüzü,oyun,oyunlar",
        "promotionalText": "Stack to Space Challenge 22 Aralık – 21 Ocak arasında. Bırakmak için dokun, kusursuz yığ ve kuleni uzaya kadar çıkar.",
        "description": d(
            "Bırakmak için dokun. Kusursuz yığ. Kuleni şehirden uzayın kıyısına kadar yükselt.",
            "Kulenin üstünde yeni bir kat sağa sola kayar: bırakmak için dokun. Kenardan taşan kısım kesilir, yani her hata kuleni inceltir. PERFECT serileri yaparak genişliği geri kazan ve altın kule oluştur. Her 25 katta gökyüzü değişir ve yeni bir zorluk gelir: bulutlar ve rüzgar, stratosfer, yörünge ve derin uzay.",
            "• Tek parmakla oynanır\n• PERFECT serileri ve altın kuleler\n• Açılacak 5 bina stili\n• Game Center sıralaması\n• Kuleni paylaş ve arkadaşlarına meydan oku\n• iPhone ve iPad için",
            "ASCENT reklamlı ve ücretsizdir. Tek seferlik satın alma, banner ve oyun arası reklamları kaldırır.",
            "Oyun içi metinler İngilizcedir."),
    },
}
LOCALES["es-ES"] = dict(LOCALES["es-MX"], keywords="torre,apilar,bloques,edificio,construir,rascacielos,arcade,casual,difícil,toque,ciudad,cielo,juego")

LIMITS = (("name", 30), ("subtitle", 30), ("keywords", 100), ("promotionalText", 170), ("description", 4000))


def check():
    bad = []
    for loc, f in LOCALES.items():
        for k, lim in LIMITS:
            if len(f[k]) > lim:
                bad.append(f"{loc} {k} {len(f[k])}>{lim}")
    return bad


if __name__ == "__main__":
    print(check() or "All lengths OK")
