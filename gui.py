import random, sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import core.config as cfg
import core.data as data

FONT_LIMITS = cfg.FONT_LIMITS
DEFAULT_FONTS = cfg.DEFAULT_FONTS
GROUP_SIZE = data.GROUP_SIZE


class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("日语词汇测验")
        self.geometry("720x620")
        self.minsize(640, 500)

        conf = cfg.load()
        self.fc = conf.get("fonts", DEFAULT_FONTS.copy())
        self._rebuild_styles()

        self.all_words = []
        self.groups = []
        self.selected_words = []
        self.pool = []
        self.types = []
        self.idx = 0
        self.correct = 0
        self.wrongs = []

        self.container = ttk.Frame(self, padding=15)
        self.container.pack(fill=tk.BOTH, expand=True)

        self._try_load_data()
        self._show_home()

    # ── fonts ──

    def _f_main(self):   return ("Yu Gothic UI", self.fc["main"])
    def _f_mid(self):    return ("Yu Gothic UI", self.fc["mid"])
    def _f_large(self):  return ("Yu Gothic UI", self.fc["large"], "bold")
    def _f_btn(self):    return ("Yu Gothic UI", self.fc["btn"], "bold")
    def _f_title(self):  return ("Yu Gothic UI", self.fc["title"], "bold")
    def _f_entry(self):  return ("Yu Gothic UI", self.fc["entry"])

    def _rebuild_styles(self):
        style = ttk.Style()
        style.configure("Opt.TButton", font=self._f_btn())
        style.configure("Start.TButton", font=self._f_btn())

    def _try_load_data(self):
        self.all_words, self.groups = data.try_load_all()

    def _clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    # ── settings ──

    def _open_settings(self, return_to=None):
        dlg = tk.Toplevel(self)
        dlg.title("字体设置")
        dlg.geometry("520x450")
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.grab_set()

        frame = ttk.Frame(dlg, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="字体大小设置", font=("Yu Gothic UI", 16, "bold")).pack(anchor=tk.W, pady=(0, 10))

        sliders = {}
        for key, (lo, hi, desc) in FONT_LIMITS.items():
            rf = ttk.Frame(frame)
            rf.pack(fill=tk.X, pady=4)
            ttk.Label(rf, text=desc, font=("Yu Gothic UI", 10)).pack(anchor=tk.W)
            sf = ttk.Frame(rf)
            sf.pack(fill=tk.X)
            val = tk.IntVar(value=self.fc.get(key, DEFAULT_FONTS[key]))
            lbl = ttk.Label(sf, text=str(val.get()), width=3, font=("Yu Gothic UI", 11))
            lbl.pack(side=tk.RIGHT, padx=(5, 0))
            s = ttk.Scale(sf, from_=lo, to=hi, orient=tk.HORIZONTAL, variable=val,
                          command=lambda v, k=key, lb=lbl: lb.config(text=str(int(float(v)))))
            s.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
            sliders[key] = val

        def save():
            for k, v in sliders.items():
                self.fc[k] = v.get()
            cfg.save(fonts=self.fc)
            self._rebuild_styles()
            dlg.destroy()
            if return_to == "home":
                self._show_home()
            else:
                if self.idx > 0:
                    self._show_quiz()
                else:
                    self._show_home()

        bf = ttk.Frame(frame)
        bf.pack(fill=tk.X, pady=(12, 0))
        ttk.Button(bf, text="保存", command=save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(bf, text="取消", command=dlg.destroy).pack(side=tk.RIGHT, padx=5)

    # ── home ──

    def _show_home(self):
        self._clear()
        f = self.container

        ttk.Label(f, text="日语词汇测验", font=("Yu Gothic UI", 28, "bold")).pack(pady=(40, 5))

        if self.all_words:
            ttk.Label(f, text=f"已加载 {len(self.all_words)} 个单词", font=self._f_mid()).pack()
        else:
            ttk.Label(f, text="暂未加载词汇，请先导入", font=self._f_mid(), foreground="gray").pack()

        ttk.Button(f, text="⚙ 设置", command=lambda: self._open_settings("home")).pack(anchor=tk.NE, pady=(0, 5))

        btn_frame = ttk.Frame(f)
        btn_frame.pack(expand=True)
        s = "Start.TButton"
        ttk.Button(btn_frame, text="开始测试", command=self._show_setup, style=s, width=30).pack(pady=10)
        ttk.Button(btn_frame, text="导入词汇", command=self._import_words, style=s, width=30).pack(pady=10)
        if self.all_words:
            ttk.Button(btn_frame, text="删除词汇", command=self._show_vocab_manager, style=s, width=30).pack(pady=10)
        ttk.Button(btn_frame, text="退出", command=self.destroy, style=s, width=30).pack(pady=10)

    # ── import ──

    def _import_words(self):
        path = filedialog.askopenfilename(
            title="选择 Excel 词汇文件",
            filetypes=[("Excel 文件", "*.xlsx"), ("所有文件", "*.*")]
        )
        if not path:
            return
        try:
            dst, self.all_words, self.groups = data.import_file(path)
            cfg.save(data_path=dst)
            messagebox.showinfo("完成", f"当前共 {len(self.all_words)} 个单词（已合并，不覆盖原有词汇）")
        except Exception as e:
            messagebox.showerror("导入失败", str(e))
        self._show_home()

    # ── vocab manager ──

    def _show_vocab_manager(self):
        if not self.all_words:
            messagebox.showinfo("提示", "当前没有可管理的词汇")
            return
        self._clear()
        f = self.container

        top = ttk.Frame(f)
        top.pack(fill=tk.X)
        ttk.Label(top, text="词汇管理", font=self._f_title()).pack(side=tk.LEFT)
        ttk.Button(top, text="删除全部", command=self._delete_all).pack(side=tk.RIGHT)
        ttk.Label(f, text=f"共 {len(self.all_words)} 个单词", font=self._f_mid()).pack(anchor=tk.W, pady=(5, 0))

        canvas = tk.Canvas(f, borderwidth=0, highlightthickness=0)
        scroll = ttk.Scrollbar(f, orient=tk.VERTICAL, command=canvas.yview)
        sf = ttk.Frame(canvas)
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=5)
        scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)

        for idx, w in enumerate(self.all_words):
            rf = ttk.Frame(sf)
            rf.pack(fill=tk.X, pady=2)
            ttk.Label(rf, text=f"{w['jp']}（{w['kana']}）→ {w['cn']}", font=self._f_main()).pack(side=tk.LEFT)
            ttk.Button(rf, text="删除", command=lambda i=idx: self._del_one(i)).pack(side=tk.RIGHT)

        ttk.Button(f, text="← 返回首页", command=self._show_home).pack(pady=(8, 0))

    def _del_one(self, idx):
        if not 0 <= idx < len(self.all_words):
            return
        if not messagebox.askyesno("确认删除", f"确定要删除「{self.all_words[idx]['jp']}」吗？"):
            return
        del self.all_words[idx]
        self.groups = [self.all_words[i:i + GROUP_SIZE] for i in range(0, len(self.all_words), GROUP_SIZE)]
        data.save_words(cfg.resolve_data_path(cfg.load().get("data_file", "")), self.all_words)
        self._show_vocab_manager()

    def _delete_all(self):
        if not self.all_words:
            return
        if not messagebox.askyesno("确认删除", f"确定要删除全部 {len(self.all_words)} 个单词吗？"):
            return
        self.all_words.clear()
        self.groups.clear()
        data.delete_data_file()
        self._show_home()

    # ── setup ──

    def _show_setup(self):
        if not self.all_words:
            messagebox.showwarning("提示", "请先导入词汇文件")
            self._show_home()
            return
        self._clear()
        f = self.container

        ttk.Label(f, text="选择练习组", font=self._f_title()).pack(pady=(5, 10))
        gb = ttk.LabelFrame(f, text=f"共 {len(self.groups)} 组 · 每组 {GROUP_SIZE} 题", padding=10)
        gb.pack(fill=tk.BOTH, pady=5)
        for i, g in enumerate(self.groups):
            first, last = g[0]["jp"], g[-1]["jp"]
            ttk.Button(gb, text=f"第{i+1}组\n{first} … {last}",
                       command=lambda idx=i: self._select_group(idx), width=16).grid(
                row=i // 5, column=i % 5, padx=4, pady=4)
        ttk.Button(gb, text="全部词汇", command=self._select_all, width=16).grid(
            row=2, column=0, columnspan=5, pady=(8, 0))
        ttk.Label(f, text="题型随机混合：中译日 + 选假名", font=self._f_main(), foreground="gray").pack(pady=(10, 0))
        ttk.Button(f, text="← 返回首页", command=self._show_home).pack(pady=(8, 0))

    def _select_group(self, idx):
        self.selected_words = self.groups[idx].copy()
        self._begin()

    def _select_all(self):
        self.selected_words = self.all_words.copy()
        self._begin()

    def _begin(self):
        self.pool = self.selected_words.copy()
        random.shuffle(self.pool)
        self.types = []
        for w in self.pool:
            self.types.append("2" if (data.has_kanji(w["jp"]) and random.random() < 0.5) else "1")
        self.idx = 0
        self.correct = 0
        self.wrongs = []
        self._show_quiz()

    # ── quiz ──

    def _show_quiz(self):
        self._clear()
        if self.idx >= len(self.pool):
            self._show_result()
            return

        w = self.pool[self.idx]
        total = len(self.pool)
        qt = self.types[self.idx]
        tname = {"1": "中译日", "2": "选假名"}[qt]

        top = ttk.Frame(self.container)
        top.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(top, text=f"{self.idx + 1}/{total} [{tname}]", font=self._f_main()).pack(side=tk.LEFT)
        ttk.Label(top, text=f"正确 {self.correct}  错误 {len(self.wrongs)}", font=self._f_main()).pack(side=tk.RIGHT)
        ttk.Button(top, text="⚙", command=lambda: self._open_settings("quiz"), width=3).pack(side=tk.RIGHT, padx=(10, 0))

        prog = ttk.Progressbar(self.container, maximum=total, value=self.idx)
        prog.pack(fill=tk.X, pady=(0, 12))

        if qt == "1":
            self._show_type1(w)
        else:
            self._show_type2(w)

    def _show_type1(self, w):
        card = ttk.LabelFrame(self.container, text="中文 → 日语", padding=25)
        card.pack(fill=tk.BOTH, expand=True)
        top_area = ttk.Frame(card)
        top_area.pack(expand=True, fill=tk.BOTH)
        ttk.Label(top_area, text=w["cn"], font=self._f_large()).pack(pady=(30, 5))
        if w["kana"]:
            shown = w["kana"][0] + "〇" * max(1, len(w["kana"]) - 1)
            ttk.Label(top_area, text=f"提示：{shown}", font=self._f_mid()).pack()

        af = ttk.Frame(card)
        af.pack(fill=tk.X, pady=(0, 5))
        entry = ttk.Entry(af, font=self._f_entry())
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8), ipady=4)
        entry.focus()

        def submit():
            ans = entry.get().strip()
            if ans in (w["jp"], w["kana"]):
                self.correct += 1
            else:
                self.wrongs.append(w)
            self.idx += 1
            self._show_quiz()

        ttk.Button(af, text="确认", command=submit).pack(side=tk.RIGHT)
        entry.bind("<Return>", lambda e: submit())

    def _show_type2(self, w):
        card = ttk.LabelFrame(self.container, text="日语汉字 → 选假名", padding=25)
        card.pack(fill=tk.BOTH, expand=True)
        card.columnconfigure(0, weight=1)
        card.rowconfigure(0, weight=1)

        ttk.Label(card, text=w["jp"], font=self._f_large()).pack(expand=True, pady=20)

        correct = w["kana"]
        distractors = [x["kana"] for x in self.selected_words if x["kana"] != correct]
        random.shuffle(distractors)
        opts = [correct] + distractors[:3]
        random.shuffle(opts)
        labels = ["A", "B", "C", "D"]

        bf = ttk.Frame(card)
        bf.pack(fill=tk.BOTH, pady=(5, 0))
        for i in range(2):
            bf.columnconfigure(i, weight=1)

        def pick(label):
            if opts[labels.index(label)] == correct:
                self.correct += 1
            else:
                self.wrongs.append(w)
            self.idx += 1
            self._show_quiz()

        for i, (lbl, opt) in enumerate(zip(labels, opts)):
            ttk.Button(bf, text=f"  {lbl}. {opt}  ",
                       command=lambda lb=lbl: pick(lb), style="Opt.TButton").grid(
                row=i // 2, column=i % 2, padx=8, pady=6, sticky="ew")

    # ── result ──

    def _show_result(self):
        self._clear()
        f = self.container
        total = len(self.pool)
        pct = self.correct / total * 100 if total else 0

        ttk.Label(f, text="测验完成！", font=("Yu Gothic UI", 22, "bold")).pack(pady=(5, 5))
        ttk.Label(f, text=f"{self.correct}/{total} ({pct:.1f}%)", font=self._f_mid()).pack()
        prog = ttk.Progressbar(f, maximum=total, value=self.correct)
        prog.pack(fill=tk.X, pady=10)

        if self.wrongs:
            wb = ttk.LabelFrame(f, text="错题回顾", padding=10)
            wb.pack(fill=tk.BOTH, expand=True)
            cv = tk.Canvas(wb, borderwidth=0, highlightthickness=0)
            sc = ttk.Scrollbar(wb, orient=tk.VERTICAL, command=cv.yview)
            sf = ttk.Frame(cv)
            sf.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
            cv.create_window((0, 0), window=sf, anchor="nw")
            cv.configure(yscrollcommand=sc.set)
            cv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            sc.pack(side=tk.RIGHT, fill=tk.Y)

            for w in self.wrongs:
                ttk.Label(sf, text=f"{w['cn']} → {w['jp']}（{w['kana']}）",
                          font=self._f_main()).pack(anchor=tk.W, pady=2)

            def on_mw(e):
                cv.yview_scroll(int(-1 * (e.delta / 120)), "units")
            cv.bind_all("<MouseWheel>", on_mw)

        bf = ttk.Frame(f)
        bf.pack(fill=tk.X, pady=(12, 0))
        ttk.Button(bf, text="再来一轮", command=self._begin).pack(side=tk.LEFT, padx=5)
        if self.wrongs:
            ttk.Button(bf, text="重做错题", command=self._retry).pack(side=tk.LEFT, padx=5)
        ttk.Button(bf, text="返回首页", command=self._show_home).pack(side=tk.LEFT, padx=5)

    def _retry(self):
        self.pool = self.wrongs.copy()
        random.shuffle(self.pool)
        self.types = []
        for w in self.pool:
            self.types.append("2" if (data.has_kanji(w["jp"]) and random.random() < 0.5) else "1")
        self.idx = 0
        self.correct = 0
        self.wrongs = []
        self._show_quiz()


if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()
