"""Tkinter desktop app for the sanitizer tool."""

from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sanitizer.file_processor import SUPPORTED_SUFFIXES, export_file, is_supported, preview_file
from sanitizer.keyword_store import Keyword, KeywordStore, normalize_keyword
from sanitizer.version import __version__


APP_TITLE = "脱敏脱密小工具"
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[2]
DATA_PATH = APP_DIR / "data" / "keywords.json"
ICON_PATH = APP_DIR / "assets" / "app.ico"


class SanitizerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"{APP_TITLE} v{__version__}")
        self.geometry("820x560")
        self.minsize(760, 500)
        if ICON_PATH.exists():
            try:
                self.iconbitmap(str(ICON_PATH))
            except tk.TclError:
                pass

        self.store = KeywordStore(DATA_PATH)
        self.keywords: list[Keyword] = self._safe_load_keywords()
        self.current_file: Path | None = None

        self.keyword_text = tk.StringVar()
        self.replacement_text = tk.StringVar()
        self.file_text = tk.StringVar(value="未选择文件")
        self.status_text = tk.StringVar(value="就绪")

        self._build_ui()
        self._refresh_keywords()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        root = ttk.Frame(self, padding=14)
        root.grid(row=0, column=0, sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        title = ttk.Label(root, text=f"{APP_TITLE} v{__version__}", font=("", 16, "bold"))
        title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        keyword_frame = ttk.LabelFrame(root, text="关键词管理", padding=10)
        keyword_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        keyword_frame.columnconfigure(0, weight=1)
        keyword_frame.rowconfigure(0, weight=1)

        columns = ("keyword", "replacement")
        self.keyword_tree = ttk.Treeview(keyword_frame, columns=columns, show="headings", height=14)
        self.keyword_tree.heading("keyword", text="关键词")
        self.keyword_tree.heading("replacement", text="替换为")
        self.keyword_tree.column("keyword", width=180)
        self.keyword_tree.column("replacement", width=120)
        self.keyword_tree.grid(row=0, column=0, columnspan=3, sticky="nsew")
        self.keyword_tree.bind("<<TreeviewSelect>>", self._on_keyword_select)

        scroll = ttk.Scrollbar(keyword_frame, orient="vertical", command=self.keyword_tree.yview)
        scroll.grid(row=0, column=3, sticky="ns")
        self.keyword_tree.configure(yscrollcommand=scroll.set)

        ttk.Label(keyword_frame, text="关键词").grid(row=1, column=0, sticky="w", pady=(10, 0))
        ttk.Label(keyword_frame, text="拼音首字母").grid(row=1, column=1, sticky="w", pady=(10, 0))
        ttk.Entry(keyword_frame, textvariable=self.keyword_text).grid(row=2, column=0, sticky="ew", padx=(0, 6))
        ttk.Entry(keyword_frame, textvariable=self.replacement_text, width=16).grid(row=2, column=1, sticky="ew", padx=(0, 6))
        ttk.Button(keyword_frame, text="添加/更新", command=self._add_keyword).grid(row=2, column=2, sticky="ew")
        ttk.Button(keyword_frame, text="删除选中", command=self._delete_keyword).grid(row=3, column=2, sticky="ew", pady=(8, 0))

        file_frame = ttk.LabelFrame(root, text="文件处理", padding=10)
        file_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        file_frame.columnconfigure(0, weight=1)

        ttk.Label(file_frame, textvariable=self.file_text, wraplength=340).grid(row=0, column=0, sticky="ew")
        ttk.Button(file_frame, text="选择文件", command=self._choose_file).grid(row=1, column=0, sticky="ew", pady=(10, 0))
        ttk.Button(file_frame, text="统计命中", command=self._preview).grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(file_frame, text="导出替换文件", command=self._export).grid(row=3, column=0, sticky="ew", pady=(8, 0))

        self.result_box = tk.Text(file_frame, height=15, wrap="word")
        self.result_box.grid(row=4, column=0, sticky="nsew", pady=(12, 0))
        file_frame.rowconfigure(4, weight=1)

        status = ttk.Label(root, textvariable=self.status_text)
        status.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))

    def _safe_load_keywords(self) -> list[Keyword]:
        try:
            return self.store.load()
        except Exception as error:
            messagebox.showwarning(APP_TITLE, f"词库读取失败，将使用空词库。\n{error}")
            return []

    def _refresh_keywords(self) -> None:
        self.keyword_tree.delete(*self.keyword_tree.get_children())
        for item in self.keywords:
            self.keyword_tree.insert("", "end", values=(item.text, item.replacement))
        self.status_text.set(f"已加载 {len(self.keywords)} 个关键词")

    def _save_keywords(self) -> None:
        self.store.save(self.keywords)
        self._refresh_keywords()

    def _add_keyword(self) -> None:
        try:
            item = normalize_keyword(self.keyword_text.get(), self.replacement_text.get())
        except ValueError as error:
            messagebox.showwarning(APP_TITLE, str(error))
            return

        self.keywords = [old for old in self.keywords if old.text != item.text]
        self.keywords.append(item)
        self._save_keywords()
        self.keyword_text.set("")
        self.replacement_text.set("")

    def _delete_keyword(self) -> None:
        selected = self.keyword_tree.selection()
        if not selected:
            return
        texts = {self.keyword_tree.item(row, "values")[0] for row in selected}
        self.keywords = [item for item in self.keywords if item.text not in texts]
        self._save_keywords()

    def _on_keyword_select(self, _event: object) -> None:
        selected = self.keyword_tree.selection()
        if not selected:
            return
        keyword, replacement = self.keyword_tree.item(selected[0], "values")
        self.keyword_text.set(keyword)
        self.replacement_text.set(replacement)

    def _choose_file(self) -> None:
        patterns = " ".join(f"*{suffix}" for suffix in sorted(SUPPORTED_SUFFIXES))
        filename = filedialog.askopenfilename(
            title="选择需要处理的文件",
            filetypes=[("支持的文件", patterns), ("所有文件", "*.*")],
        )
        if not filename:
            return
        path = Path(filename)
        if not is_supported(path):
            messagebox.showwarning(APP_TITLE, f"暂不支持此文件类型：{path.suffix}")
            return
        self.current_file = path
        self.file_text.set(str(path))
        self.result_box.delete("1.0", "end")
        self.status_text.set("文件已选择")

    def _preview(self) -> None:
        if not self._ready_for_file_action():
            return
        assert self.current_file is not None
        try:
            summary = preview_file(self.current_file, self.keywords)
        except Exception as error:
            messagebox.showerror(APP_TITLE, str(error))
            return
        self._show_counts(summary.counts)
        self.status_text.set(f"命中 {summary.total} 处")

    def _export(self) -> None:
        if not self._ready_for_file_action():
            return
        assert self.current_file is not None
        default_name = f"{self.current_file.stem}_脱敏{self.current_file.suffix}"
        filename = filedialog.asksaveasfilename(
            title="导出替换后的文件",
            initialfile=default_name,
            defaultextension=self.current_file.suffix,
            filetypes=[("同类型文件", f"*{self.current_file.suffix}"), ("所有文件", "*.*")],
        )
        if not filename:
            return
        try:
            summary = export_file(self.current_file, Path(filename), self.keywords)
        except Exception as error:
            messagebox.showerror(APP_TITLE, str(error))
            return
        self._show_counts(summary.counts)
        messagebox.showinfo(APP_TITLE, f"导出完成：\n{summary.path}")
        self.status_text.set(f"导出完成，替换 {summary.total} 处")

    def _ready_for_file_action(self) -> bool:
        if not self.keywords:
            messagebox.showwarning(APP_TITLE, "请先添加关键词")
            return False
        if self.current_file is None:
            messagebox.showwarning(APP_TITLE, "请先选择文件")
            return False
        return True

    def _show_counts(self, counts: dict[str, int]) -> None:
        self.result_box.delete("1.0", "end")
        if not counts:
            self.result_box.insert("end", "未命中关键词")
            return
        total = sum(counts.values())
        lines = [f"总命中：{total} 处", ""]
        lines.extend(f"{key}：{value} 处" for key, value in sorted(counts.items()))
        self.result_box.insert("end", "\n".join(lines))


def main() -> None:
    if "--version" in sys.argv:
        print(__version__)
        return
    if "--smoke" in sys.argv:
        print(f"{APP_TITLE} {__version__} OK")
        return
    app = SanitizerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
