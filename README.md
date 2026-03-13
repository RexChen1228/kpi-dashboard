# 📊 部門 KPI Dashboard

## 安裝步驟（只需做一次）

```bash
# 1. 安裝 Python（如果還沒有）
#    https://www.python.org/downloads/

# 2. 安裝需要的套件
pip install streamlit plotly pandas

# 3. 進入資料夾
cd kpi_dashboard

# 4. 啟動 Dashboard
streamlit run app.py
```

瀏覽器會自動打開 http://localhost:8501

---

## 每週使用方式

1. 執行 `streamlit run app.py`
2. 在左側選擇部門（RDPM / QTC / GTSD / EQM / SQA）
3. 點開「✏️ 更新數據」區塊
4. 填入本週數字，按「儲存」
5. 給主管看總覽頁即可

---

## 資料存在哪裡？

所有數據自動存在 `kpi_data.json` 檔案中。
可以備份這個檔案，或用 Excel 管理後匯入。

---

## 資料夾結構

```
kpi_dashboard/
├── app.py           ← 主程式（不需修改）
├── kpi_data.json    ← 資料檔（自動產生）
└── README.md        ← 這份說明
```
