# Mac／Acer 專案程式碼同步

私人 GitHub 庫：`zachary251217/michael-agent`。Mac 與 Acer 各有一份 Git 專案；GitHub 保存程式碼及文件的提交紀錄。Michael 的實際執行、記憶、對話、憑證與提醒資料仍以 Acer 為準，不會隨 Git 同步。音檔不進 Git。

在任一台電腦開始編輯前，到 `michael-agent` 資料夾執行：

```bash
git status
git pull --ff-only origin main
```

完成修改後，先用 `git status` 查看檔名。只加入這次要提交的檔案，例如修改 README 時執行 `git add README.md`；其他檔案就改填實際檔名。再檢查、提交與推送：

```bash
git diff --cached --check
git commit -m "簡述本次修改"
git push origin main
```

另一台電腦在下次編輯前執行 `git pull --ff-only origin main`。這是每次提交後同步，不是即時鏡像。若 `pull --ff-only` 停止，表示本機有未整合的提交或修改；先保留現場並檢查 `git status`，不要使用 `git reset --hard` 或強制推送。兩台同時改同一檔案可能需要人工處理衝突。

Acer 拉下網頁程式碼修改後，重新啟動網頁服務才會套用 Python 程式：

```bash
systemctl --user restart michael-web.service
```

只同步這個專案的 Git 追蹤檔案。`~/.hermes/`、`web/data/`、`.env`、Google 授權、錄音與模型檔都不應提交。編輯後先看 `git status`，避免把私人資料加入 Git。
