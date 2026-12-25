# LINE@ 6 格圖文選單工坊（line-rich-menu-studio）

免開 Photoshop、免買 Canva Pro、零 API 費用！只要改一份 JSON 設定檔（或直接跟你的 AI Agent 講話），就能在幾分鐘內做出 **精準 `2500 × 1686 px`、高對比手機好讀、符合 LINE 雙重上傳規格** 的大型 6 格圖文選單（Rich Menu）。

> 本套件採 **100% 去識別化通用設計**，可直接套用於餐飲、診所、美業、顧問、補教、營造、電商等任何 LINE 官方帳號。

![LINE 6格圖文選單預覽](./examples/sample_preview.jpg)

---

## 功能亮點

- **精準規格零失誤**：自動產生 `2500 × 1686 px` 的無損 PNG（`< 10 MB`，後台適用）與壓縮 JPG（`< 1 MB`，後台與 Messaging API 皆適用）。
- **4 套商業高對比配色主題**：
  | 主題代碼 | 視覺風格 | 適合產業 |
  | :--- | :--- | :--- |
  | `navy-gold` | 深海軍藍 × 香檳金 | 專業服務、工程、財會、法務、B2B |
  | `obsidian-gold` | 暖黑 × 尊爵金 | 精品、房地產、高階課程、顧問 |
  | `forest-cream` | 森林綠 × 暖白米金 | 診所、餐飲、旅宿、生活風格、美業 |
  | `indigo-cyan` | 科技靛藍 × 冰青白 | SaaS、AI 工具、數位服務、線上教學 |
- **10 種向量 SVG 圖示內建**：`globe`、`price`、`upload`、`coupon`、`social`、`phone`、`calendar`、`chat`、`qa`、`map`。
- **完整上架 SOP**：內建 `SKILL.md`，支援讓 AI Agent 幫你在 LINE Official Account Manager 後台填好所有欄位並核對上線，**保留手機版 LINE 官方帳號 App 可視可編**。

---

## 環境需求（全免費）

1. **Python 3.8+**
2. **Pillow**（圖片驗證與壓縮）：
   ```bash
   pip install pillow
   ```
3. **Microsoft Edge 或 Google Chrome**（任一即可，用於無頭瀏覽器精準渲染截圖）。

---

## 3 分鐘快速上手（純指令產圖）

1. 複製範例設定檔 `examples/sample_config.json`，改成你的品牌名稱、主題與 6 格文字：
   ```bash
   cp examples/sample_config.json my_menu.json
   ```
2. 執行產圖腳本（加上 `--copy-downloads` 會順手複製一份到「下載」資料夾，方便上傳）：
   ```bash
   python scripts/render_richmenu.py --config my_menu.json --out ./output --copy-downloads
   ```
3. 前往 [LINE Official Account Manager](https://manager.line.biz/) → **聊天室相關 → 圖文選單 → 建立**：
   - 版型選擇「**大（2500px × 1686px）**」第一個 **6 格（3×2）**。
   - 圖片選擇「**上傳圖片並套用**」，選取 `output/richmenu_6grid.jpg`（或 `richmenu_6grid.png`）。
   - 依序填寫 A～F 六格的「連結」或「文字」動作 → 右上角按「**儲存**」即可上線！

---

## 搭配 AI Agent 使用（Antigravity / 支援 SKILL.md 的代理工具）

將整個 `line-rich-menu-studio` 資料夾複製到你的工作區技能目錄：

```text
<你的工作區>/.agents/skills/line-rich-menu-studio/
```

接著直接跟 Agent 說：
> 「幫我用 `line-rich-menu-studio` 製作我們品牌的 LINE@ 6 格圖文選單，主題用 `forest-cream`，六格分別要放：預約服務、價格說明、常見問答、新客優惠、IG 粉專、急件聯絡。」

Agent 會自動幫你對齊文案、產圖、檢查尺寸與文字排版，並在支援瀏覽器操控工具的環境中協助完成後台填表。

---

## `config.json` 欄位說明

```json
{
  "theme": "navy-gold",
  "brand_mark": "你的品牌名稱・簡短副標",
  "cells": [
    {
      "id": "A",
      "icon": "globe",
      "title": "官網總覽",
      "subtitle": "服務內容一覽",
      "cta": "點擊開啟網站 →",
      "badge": "",
      "highlight": "none"
    }
  ]
}
```

- `cells` 陣列固定 6 筆，依序對應：`A`（上左）、`B`（上中）、`C`（上右）、`D`（下左）、`E`（下中）、`F`（下右）。
- `badge`：選填，右上角小角標（建議 4～6 字，如 `新客優惠`、`預約優先`）。
- `highlight`：選填，`"none"`（預設一般框）、`"soft"`（微亮金框，適合優惠格）、`"strong"`（高亮度強調框，適合主要轉換／聯絡格）。
- `brand_mark`：選填，底部置中極簡品牌字樣（留空則不顯示）。

---

## 常見問題（FAQ）

**Q1：按鈕設成「文字」觸發客服回覆，會扣每月免費訊息則數嗎？**  
不會。使用者點擊圖文選單送出文字時，系統使用的是 Reply API（被動回覆），不計入每月群發／Push 額度。

**Q2：一定要用 JPG 嗎？PNG 可以直接上傳嗎？**  
在 LINE Official Account Manager **網頁後台**上傳時，上限是 **10 MB**，因此 JPG 與 PNG 都能直接用；但若未來改走 **LINE Messaging API** 上傳，官方限制 **1 MB**，請使用本腳本自動產出的 `richmenu_6grid.jpg`。

**Q3：更新後手機上看不到新選單？**  
請先退出該官方帳號的聊天室再重新點進去（觸發手機快取刷新），並確認後台「圖文選單」清單中該項目的使用期間涵蓋今天。

---

## 授權

本教學套件以 MIT 授權釋出，歡迎自由修改、分享與商業使用（請替換為你自己的品牌文案與網址）。
