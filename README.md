# size-gate

大文件一旦进了 git，后面很难清。提交前看一眼暂存区里新增的文件有没有超过上限。

```powershell
python size_gate.py D:\你的仓库
python size_gate.py D:\你的仓库 --max-mb 5
```

默认 10 MB。只看这次新增的文件，已经在历史里的不动。超过就用退出码 1，方便接在 pre-commit 里。

不修改暂存区，不删除文件。

## 许可

MIT
