# Flexmigo

在瀏覽器裡看 3D 人體做健身和瑜伽動作，同時看到每塊肌肉出多少力。先選部位，再選肌肉，再選動作；也可以直接點身體上的肌肉，找出練它的動作。

An interactive 3D body that shows which muscles work in 72 gym and yoga movements, for a male and a female body, right in the browser.

- 72 個動作，男女兩種身體
- 五種畫面：外觀、圖解、寫實、透視、骨骼
- 每塊肌肉標示主力、輔助或穩定；有肌電研究的用實測值，沒有的用力學推算，只寫等級

線上版：https://flexmigo.aronlab.dev（準備中）

## 打開來看

純靜態網頁，不用安裝或編譯：

```bash
cd walker && python3 -m http.server 8000
```

然後開 http://localhost:8000 。

## 資料夾

| 資料夾 | 內容 |
|---|---|
| `walker/` | 產品本身：頁面、3D 引擎、身體、衣服和每個動作的資料 |
| `tools/` | 製作資料用的腳本（姿勢、布料、肌肉、打包）。照開發過程原樣保留，路徑換成了 `$FLEXMIGO`、`$WORK`，不能直接執行，當作做法的紀錄 |
| `logo/` | 標誌 |

## 還在修的地方

- 前蹲的手肘偏低、肩推起始的前臂外斜，正在照標準重做
- 部分槓鈴動作的槓會壓進身體或衣服
- 女生臥推、單手划船、棒式和器材接觸的地方會陷進去

這是學習動作用的示意，不是醫療或訓練建議。

## 授權

不同部分的授權不同，完整來源、作者和改動寫在 [walker/LICENSE.txt](walker/LICENSE.txt)：

- 人體肌肉骨骼 `walker/body.bin`，以及由它算出來的 `walker/shell.bin`、`walker/fem.bin`、`walker/handb.bin`：**CC BY-SA 4.0**。改自 [Écorché](https://github.com/Charleeh/ecorche)，它以 BodyParts3D（© The Database Center for Life Science，CC BY 4.0）為基礎
- 皮膚 `walker/skin.bin`：CC0，來自 MakeHuman／MPFB2
- 衣服版型：GarmentCode，MIT；three.js：MIT
- 肌電和步態資料：CC0 或 CC BY，逐項列在 LICENSE.txt 和頁面的來源說明
- 其餘程式碼和動作資料：© 2026 Aron，保留所有權利

Aron
