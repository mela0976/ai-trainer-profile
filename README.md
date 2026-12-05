# 蔡政霖 Cheng-Lin Tsai 個人網站

AI Agent、企業應用與人才賦能。白色簡約介面、Google Sans Flex / Noto Sans TC、Flaticon UIcons Regular Rounded 圖示。

網站：https://mela0976.github.io/ai-trainer-profile/

GitHub：https://github.com/mela0976

## 預覽

```sh
python3 -m http.server 4173
```

`index.html` 為繁中內容；英文版 `en/index.html` 與日文版 `ja/index.html` 由 `python3 tools/build_i18n.py` 從繁中版產生（譯文在該腳本裡，改了繁中內容要重跑；原稿字串對不上時腳本會停下並列出來），不要直接改產生的檔案。`style.css` 為版面；`app.js` 為情境切換、手機導覽與分享互動；`cinema.js` 為作品區電影捲動（GSAP ScrollTrigger + Lenis，CDN 載入失敗或開啟「減少動態效果」時退回原生橫向捲動）。`sitemap.xml`、`llms.txt` 與頁內 JSON-LD 供搜尋引擎與 AI 引用。GitHub Pages 從 main 根目錄部署。Google Sites 以整頁嵌入此網站，更新GitHub Pages後即可顯示新版。

AI Agent 工作台為流程示意，不呼叫實際模型。教學規模依本人原站累積紀錄，非即時統計。

## 圖示來源

Uicons by [Flaticon](https://www.flaticon.com/uicons)，4.0.0 Regular Rounded。使用17個glyph的本地webfont子集，保留原輪廓；頁尾保留署名。來源與授權入口記錄於 `assets/icons/SOURCE.md`。

## 產品與專案

[前往圖文作品集與使用手冊](projects/README.md)：決策之城 Decision City、EchoWall、LINE AI 助理。介紹與手冊公開，私有產品原始碼維持原權限。
