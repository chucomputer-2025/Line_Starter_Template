# Line_Starter_Template

## 定位

本 repo 是 LINE 動態貼圖專案模板（Starter Template），供課程教學與學生作業使用：學生由本模板建立自己的貼圖專案 repo，依統一的資料夾結構放置主圖、貼圖成品與原始素材，並在繳交或送審前以檢查清單逐項確認規格。本模板附 AI LINE 貼圖教材：打包與驗收程式（`scripts/`）、雙貓範例拼圖與預覽（`examples/`）、Word 講義（`docs/LINE.docx`）。

## 適用課程

- LINE 貼圖／動態貼圖製作相關課程
- 數位繪圖、影像處理與文創商品設計相關課程
- 需要製作並繳交貼圖成品的專題／作業

實際適用學期、班級與作業範圍，以授課教師公告為準。

## 貼圖規格

以下為課程使用的實際規格；官方規格如有更新，**以 LINE 官方公告為準，製作前務必查官方規格**（LINE Creators Market 官方製作準則），送審前請再次對照。

| 項目 | 規格 |
| --- | --- |
| 靜態貼圖 | 370×320 px |
| 主圖 | 240×240 px |
| 標籤圖（聊天室標籤圖） | 96×74 px |
| 動態貼圖 | 320×270 px |
| 貼圖數量 | 8／16／24／32／40 張 |

上架（送審）前請逐項完成 `docs/CHECKLIST.md` 的檢查：尺寸、格式、數量、版權。

## 快速開始

在 Windows 上開啟終端機，於 repo 根目錄依序執行：

```bat
py -3 -m venv .venv
.venv\Scripts\activate
python -m pip install Pillow
python scripts/line_pack.py static examples/sticker_sheet_clean.png --grid 2x4 --out auto_v1.zip
python scripts/check_pack.py auto_v1.zip
```

- `scripts/line_pack.py`：打包程式，將拼圖依格線（範例為 `--grid 2x4`）切分並打包為貼圖 zip。
- `scripts/check_pack.py`：驗收程式，檢查打包結果是否符合規格。
- `scripts/prepare_source.py`：素材前處理程式，準備打包前的來源圖。

## 資料夾說明

本模板 repo 包含下列檔案與資料夾：

| 路徑 | 說明 |
| --- | --- |
| `README.md` | 本說明文件：定位、適用課程、規格、快速開始、學生使用步驟與隱私規則。 |
| `scripts/line_pack.py` | 貼圖打包程式。 |
| `scripts/check_pack.py` | 打包結果驗收程式。 |
| `scripts/prepare_source.py` | 素材前處理程式。 |
| `examples/sticker_sheet_clean.png` | 雙貓範例拼圖（AI 生成），供快速開始指令測試。 |
| `examples/preview.png` | 範例預覽圖（AI 生成）。 |
| `docs/LINE.docx` | Word 講義。 |
| `docs/CHECKLIST.md` | 上架前檢查清單：尺寸、格式、數量、版權逐項確認。 |
| `assets/README.md` | 貼圖素材放置說明：主圖放 `assets/main/`、貼圖成品放 `assets/stickers/`、原始繪圖檔放 `assets/source/`。 |
| `.vscode/settings.json` | VS Code 工作區設定：UTF-8 編碼、editor tabSize 4。 |
| `.gitignore` | 忽略 `.env` 與作業系統／編輯器暫存檔等不應上傳的檔案。 |

學生建立自己的專案 repo 後，請依 `assets/README.md` 的分類放置素材；`assets/main/`、`assets/stickers/`、`assets/source/` 等子資料夾於放入第一個檔案時建立即可。

## 範例圖與權利提醒

- `examples/` 內的範例圖（雙貓拼圖與預覽）為 **AI 生成**，僅供課程教學與流程測試。
- 公開使用、送審或販售前，請自行確認作品權利（包含 AI 生成圖的使用條款與第三方權利），素材版權自負。

## 學生使用步驟

1. **建立自己的 repo**：在本模板頁面點選 **Use this template → Create a new repository**；若教師指示改用 fork，則點選 **Fork**。
2. **命名**：依教師公告的命名規則命名自己的 repo（例如課程代號＋作業編號）；未公告時，使用能辨識課程與作業的名稱，不要使用完整學號或完整姓名（見隱私規則）。
3. **製作**：製作前先查 LINE 官方規格，再將主圖、貼圖成品與原始素材依 `assets/README.md` 分類放置；所有文字檔案一律使用 UTF-8 編碼。可先以快速開始指令用範例圖跑通打包與驗收流程。
4. **檢查與繳交**：完成後逐項勾選 `docs/CHECKLIST.md`，並以 `scripts/check_pack.py` 驗收打包結果；commit 並 push 到自己的 repo，再將該 repo 的連結依教師公告的方式繳交；繳交前請開啟連結確認最新檔案齊全。

## 隱私規則

- 檔名、資料夾名與 commit 訊息中，**不要使用完整學號或完整姓名**；repo 名稱同樣避免，改用教師公告的代號或匿名識別方式。
- **素材版權自負**：請使用自己創作或已取得授權的素材，不要直接使用他人角色、照片、商標或未授權圖片；AI 生成素材公開使用前請確認作品權利。
- 不要將密碼、Token 或其他個人敏感資訊 commit 到 GitHub。
