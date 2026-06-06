"""
Kalkulator Kombinatorika - PyQt6
Fitur: Standard, Faktorial, Permutasi, Kombinasi, Peluang
"""

import sys
import math
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QPushButton, QLabel, QLineEdit,
    QStackedWidget, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor, QPalette


# ── Fungsi matematika (BigInt-safe via Python int) ──────────────────────────

def fact(n: int) -> int:
    if n < 0:
        raise ValueError("n harus ≥ 0")
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def comb(n: int, r: int) -> int:
    if r < 0 or r > n:
        return -1
    return math.comb(n, r)


def perm(n: int, r: int) -> int:
    if r < 0 or r > n:
        return -1
    return math.perm(n, r)


def gcd(a: int, b: int) -> int:
    return math.gcd(a, b)


def format_num(n) -> str:
    if isinstance(n, float):
        if not math.isfinite(n):
            return "Error"
        if n == int(n):
            return f"{int(n):,}".replace(",", ".")
        return f"{n:.10g}"
    return f"{n:,}".replace(",", ".")


# ── Widget utama ─────────────────────────────────────────────────────────────

class KalkulatorKombinatorika(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kalkulator Kombinatorika")
        self.setFixedWidth(360)
        self.setMinimumHeight(600)

        # State kalkulator standard
        self.cur = "0"
        self.prev = ""
        self.op = None
        self.just_evaled = False
        self.memory = 0

        self._build_ui()
        self._apply_style()

    # ── UI Builder ────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        header = QHBoxLayout()
        header.setContentsMargins(14, 12, 14, 6)
        self.mode_label = QLabel("Standard")
        self.mode_label.setObjectName("modeLabel")
        header.addWidget(self.mode_label)
        header.addStretch()
        root.addLayout(header)

        # Tab mode
        tab_row = QHBoxLayout()
        tab_row.setContentsMargins(12, 0, 12, 8)
        tab_row.setSpacing(4)
        self.tabs = []
        modes = [("Standard", "standard"), ("n!", "faktorial"),
                 ("P(n,r)", "permutasi"), ("C(n,r)", "kombinasi"), ("Peluang", "peluang")]
        for label, key in modes:
            btn = QPushButton(label)
            btn.setObjectName("tab")
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, k=key: self._switch_mode(k))
            tab_row.addWidget(btn)
            self.tabs.append((btn, key))
        self.tabs[0][0].setChecked(True)
        root.addLayout(tab_row)

        # Display
        disp_frame = QFrame()
        disp_frame.setObjectName("displayFrame")
        disp_layout = QVBoxLayout(disp_frame)
        disp_layout.setContentsMargins(14, 10, 14, 10)
        disp_layout.setSpacing(2)
        self.expr_label = QLabel("")
        self.expr_label.setObjectName("exprLabel")
        self.expr_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.main_label = QLabel("0")
        self.main_label.setObjectName("mainLabel")
        self.main_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.main_label.setWordWrap(True)
        disp_layout.addWidget(self.expr_label)
        disp_layout.addWidget(self.main_label)
        root.addWidget(disp_frame)
        root.setContentsMargins(12, 0, 12, 0)

        # Step panel
        self.step_frame = QFrame()
        self.step_frame.setObjectName("stepFrame")
        self.step_frame.setVisible(False)
        step_layout = QVBoxLayout(self.step_frame)
        step_layout.setContentsMargins(12, 8, 12, 8)
        self.step_label = QLabel("")
        self.step_label.setObjectName("stepLabel")
        self.step_label.setWordWrap(True)
        self.step_label.setTextFormat(Qt.TextFormat.RichText)
        step_layout.addWidget(self.step_label)
        root.addWidget(self.step_frame)

        # Memory row
        mem_row = QHBoxLayout()
        mem_row.setContentsMargins(12, 2, 12, 4)
        mem_row.setSpacing(0)
        for label, slot in [("MC", self._mem_clear), ("MR", self._mem_recall),
                             ("M+", self._mem_plus), ("M−", self._mem_minus),
                             ("MS", self._mem_store)]:
            mb = QPushButton(label)
            mb.setObjectName("memBtn")
            mb.clicked.connect(slot)
            mem_row.addWidget(mb)
        root.addLayout(mem_row)

        # Stacked: standard buttons / combo panel
        self.stack = QStackedWidget()

        # Page 0 – standard keypad
        std_page = QWidget()
        std_grid = QGridLayout(std_page)
        std_grid.setSpacing(1)
        std_grid.setContentsMargins(0, 0, 0, 0)
        buttons = [
            ("%", "pct", "fn"),    ("CE", "ce", "fn clr"), ("C", "c", "fn clr"),  ("⌫", "del", "fn"),
            ("¹⁄ₓ", "inv", "fn"), ("x²", "sq", "fn"),     ("²√x", "sqrt", "fn"), ("÷", "/", "op"),
            ("7", "7", ""),        ("8", "8", ""),           ("9", "9", ""),         ("×", "*", "op"),
            ("4", "4", ""),        ("5", "5", ""),           ("6", "6", ""),         ("−", "-", "op"),
            ("1", "1", ""),        ("2", "2", ""),           ("3", "3", ""),         ("+", "+", "op"),
            ("+/−", "neg", "fn"),  ("0", "0", ""),           (",", ".", ""),          ("=", "=", "eq"),
        ]
        for idx, (lbl, val, cls) in enumerate(buttons):
            r, c = divmod(idx, 4)
            b = QPushButton(lbl)
            b.setObjectName("btn_" + cls.replace(" ", "_") if cls else "btn")
            b.setMinimumHeight(54)
            b.clicked.connect(lambda _, v=val: self._press(v))
            std_grid.addWidget(b, r, c)
        self.stack.addWidget(std_page)

        # Page 1 – combo panel (placeholder, diganti tiap switch mode)
        self.combo_page = QWidget()
        self.stack.addWidget(self.combo_page)

        root.addWidget(self.stack)

    # ── Styling ────────────────────────────────────────────────────────────────

    def _apply_style(self):
        self.setStyleSheet("""
        QWidget { background: #f3f3f3; font-family: 'Segoe UI', Arial, sans-serif; }

        #modeLabel { font-size: 20px; font-weight: 500; color: #1a1a1a; }

        #tab {
            font-size: 11px; padding: 5px 2px;
            background: transparent; border: 1px solid #ddd;
            border-radius: 6px; color: #555;
        }
        #tab:hover { background: #f0f0f0; }
        #tab:checked { background: #e8f0fe; color: #1a73e8; border-color: #a8c4f8; }

        #displayFrame {
            background: #f9f9f9; border-radius: 8px;
            margin: 0 0 6px 0; min-height: 82px;
        }
        #exprLabel { font-size: 13px; color: #999; }
        #mainLabel { font-size: 36px; color: #1a1a1a; }

        #stepFrame {
            background: #f0f4ff; border-radius: 8px;
            border: 1px solid #d0dcf8; margin-bottom: 6px;
        }
        #stepLabel { font-size: 12px; color: #444; line-height: 1.8; }

        #memBtn {
            background: transparent; border: none;
            font-size: 12px; color: #777; padding: 4px 2px;
            border-radius: 4px;
        }
        #memBtn:hover { background: #f0f0f0; }

        QPushButton[objectName="btn"] {
            background: #fff; border: none; font-size: 15px;
            color: #1a1a1a; min-height: 54px;
        }
        QPushButton[objectName="btn"]:hover { background: #f0f0f0; }
        QPushButton[objectName="btn"]:pressed { background: #e0e0e0; }

        QPushButton[objectName="btn_fn"] {
            background: #fff; border: none; font-size: 13px;
            color: #555; min-height: 54px;
        }
        QPushButton[objectName="btn_fn"]:hover { background: #f0f0f0; }

        QPushButton[objectName="btn_fn_clr"] {
            background: #fff; border: none; font-size: 13px;
            color: #c0392b; min-height: 54px;
        }
        QPushButton[objectName="btn_fn_clr"]:hover { background: #f0f0f0; }

        QPushButton[objectName="btn_op"] {
            background: #fff; border: none; font-size: 18px;
            color: #555; min-height: 54px;
        }
        QPushButton[objectName="btn_op"]:hover { background: #f0f0f0; }

        QPushButton[objectName="btn_eq"] {
            background: #0078d4; border: none; font-size: 22px;
            color: #fff; min-height: 54px; border-radius: 0;
        }
        QPushButton[objectName="btn_eq"]:hover { background: #106ebe; }
        QPushButton[objectName="btn_eq"]:pressed { background: #005a9e; }

        QLineEdit {
            height: 34px; font-size: 14px; padding: 0 10px;
            border: 1px solid #ccc; border-radius: 6px;
            background: #fff; color: #1a1a1a;
        }
        QLineEdit:focus { border-color: #0078d4; }

        QPushButton[objectName="comboCalc"] {
            background: #0078d4; color: #fff; border: none;
            border-radius: 6px; font-size: 14px; font-weight: 500;
            padding: 9px; min-height: 38px;
        }
        QPushButton[objectName="comboCalc"]:hover { background: #106ebe; }
        QPushButton[objectName="comboCalc"]:pressed { background: #005a9e; }

        QLabel[objectName="errLabel"] { font-size: 12px; color: #c0392b; }
        QLabel[objectName="comboLabel"] {
            font-size: 13px; color: #555; font-weight: 500; min-width: 20px;
        }
        """)

    # ── Mode switching ────────────────────────────────────────────────────────

    def _switch_mode(self, mode: str):
        for btn, key in self.tabs:
            btn.setChecked(key == mode)

        labels = {
            "standard": "Standard", "faktorial": "Faktorial",
            "permutasi": "Permutasi", "kombinasi": "Kombinasi", "peluang": "Peluang"
        }
        self.mode_label.setText(labels[mode])
        self._hide_step()

        if mode == "standard":
            self.stack.setCurrentIndex(0)
        else:
            self.stack.setCurrentIndex(1)
            self._build_combo_panel(mode)

    def _build_combo_panel(self, mode: str):
        # Ganti seluruh halaman agar tidak ada sisa widget lama
        old_page = self.stack.widget(1)
        new_page = QWidget()
        self.combo_layout = QVBoxLayout(new_page)
        self.combo_layout.setContentsMargins(12, 8, 12, 14)
        self.combo_layout.setSpacing(6)
        self.stack.insertWidget(1, new_page)
        self.stack.setCurrentIndex(1)
        self.stack.removeWidget(old_page)
        old_page.deleteLater()
        self.combo_page = new_page

        self.inputs = {}
        self.err_label = QLabel("")
        self.err_label.setObjectName("errLabel")

        if mode == "faktorial":
            self._add_input("n", "inp-n", "masukkan n (≥ 0)")
            self.combo_layout.addWidget(self.err_label)
            calc_btn = QPushButton("Hitung   n! =")
            calc_btn.setObjectName("comboCalc")
            calc_btn.clicked.connect(self._calc_faktorial)
            self.combo_layout.addWidget(calc_btn)

        elif mode == "permutasi":
            self._add_input("n", "inp-n", "masukkan n (> 0)")
            self._add_input("r", "inp-r", "masukkan r (0 hingga n−1)")
            self.combo_layout.addWidget(self.err_label)
            calc_btn = QPushButton("Hitung   P(n,r) =")
            calc_btn.setObjectName("comboCalc")
            calc_btn.clicked.connect(self._calc_permutasi)
            self.combo_layout.addWidget(calc_btn)

        elif mode == "kombinasi":
            self._add_input("n", "inp-n", "masukkan n (> 0)")
            self._add_input("r", "inp-r", "masukkan r (0 hingga n−1)")
            self.combo_layout.addWidget(self.err_label)
            calc_btn = QPushButton("Hitung   C(n,r) =")
            calc_btn.setObjectName("comboCalc")
            calc_btn.clicked.connect(self._calc_kombinasi)
            self.combo_layout.addWidget(calc_btn)

        elif mode == "peluang":
            self._add_input("N", "inp-N", "total bola N (≥ 2)")
            self._add_input("K", "inp-K", "bola tipe A, K < N")
            self._add_input("r", "inp-r", "bola diambil, r < N")
            self._add_input("k", "inp-k", "bola A yang diinginkan")
            self.combo_layout.addWidget(self.err_label)
            calc_btn = QPushButton("Hitung   Peluang =")
            calc_btn.setObjectName("comboCalc")
            calc_btn.clicked.connect(self._calc_peluang)
            self.combo_layout.addWidget(calc_btn)

        self.combo_layout.addStretch()

    def _add_input(self, label_text: str, key: str, placeholder: str):
        row = QHBoxLayout()
        row.setSpacing(8)
        lbl = QLabel(label_text)
        lbl.setObjectName("comboLabel")
        inp = QLineEdit()
        inp.setPlaceholderText(placeholder)
        row.addWidget(lbl)
        row.addWidget(inp)
        self.inputs[key] = inp
        self.combo_layout.addLayout(row)

    # ── Display helpers ───────────────────────────────────────────────────────

    def _set_disp(self, val: str):
        self.main_label.setText(val)
        font = self.main_label.font()
        font.setPointSize(22 if len(str(val)) > 12 else 30)
        self.main_label.setFont(font)

    def _set_expr(self, val: str):
        self.expr_label.setText(val)

    def _show_step(self, html: str):
        self.step_label.setText(html)
        self.step_frame.setVisible(True)

    def _hide_step(self):
        self.step_frame.setVisible(False)
        self.step_label.setText("")

    def _set_err(self, msg: str):
        if hasattr(self, "err_label"):
            self.err_label.setText(msg)

    # ── Standard calculator ───────────────────────────────────────────────────

    def _press(self, v: str):
        if v in "0123456789":
            if self.just_evaled:
                self.cur = "0"
                self.just_evaled = False
            self.cur = v if self.cur == "0" else self.cur + v
            self._set_disp(self.cur)
            return

        if v == ".":
            if self.just_evaled:
                self.cur = "0"
                self.just_evaled = False
            if "." not in self.cur:
                self.cur += "."
            self._set_disp(self.cur)
            return

        if v == "neg":
            self.cur = self.cur[1:] if self.cur.startswith("-") else "-" + self.cur
            self._set_disp(self.cur)
            return

        if v == "ce":
            self.cur = "0"
            self._set_disp(self.cur)
            return

        if v == "c":
            self.cur = "0"; self.prev = ""; self.op = None
            self.just_evaled = False
            self._set_disp("0"); self._set_expr(""); self._hide_step()
            return

        if v == "del":
            if self.just_evaled:
                self.cur = "0"; self._set_disp(self.cur); return
            self.cur = self.cur[:-1] if len(self.cur) > 1 else "0"
            self._set_disp(self.cur)
            return

        if v == "sq":
            n = float(self.cur)
            self.cur = str(n * n)
            self._set_expr(f"sqr({n})")
            self._set_disp(format_num(float(self.cur)))
            return

        if v == "sqrt":
            n = float(self.cur)
            if n < 0:
                self._set_disp("Error"); return
            self.cur = str(math.sqrt(n))
            self._set_expr(f"√({n})")
            self._set_disp(format_num(float(self.cur)))
            return

        if v == "inv":
            n = float(self.cur)
            if n == 0:
                self._set_disp("Error"); return
            self.cur = str(1 / n)
            self._set_expr(f"1/({n})")
            self._set_disp(format_num(float(self.cur)))
            return

        if v == "pct":
            if self.op and self.prev:
                res = float(self.prev) * float(self.cur) / 100
                self.cur = str(res)
                self._set_disp(format_num(res))
            else:
                self.cur = "0"; self._set_disp("0")
            return

        if v in ("+", "-", "*", "/"):
            if self.op and not self.just_evaled:
                res = self._calculate(float(self.prev), float(self.cur), self.op)
                self.prev = str(res)
                self._set_disp(format_num(res))
            else:
                self.prev = self.cur
            self.op = v; self.just_evaled = False; self.cur = "0"
            sym = {"+": "+", "-": "−", "*": "×", "/": "÷"}[self.op]
            self._set_expr(f"{format_num(float(self.prev))} {sym}")
            return

        if v == "=":
            if not self.op: return
            a, b = float(self.prev), float(self.cur)
            sym = {"+": "+", "-": "−", "*": "×", "/": "÷"}[self.op]
            self._set_expr(f"{format_num(a)} {sym} {format_num(b)} =")
            res = self._calculate(a, b, self.op)
            self.cur = str(res)
            self._set_disp(format_num(res))
            self.op = None; self.prev = ""; self.just_evaled = True

    def _calculate(self, a: float, b: float, op: str) -> float:
        if op == "+": return a + b
        if op == "-": return a - b
        if op == "*": return a * b
        if op == "/": return float("nan") if b == 0 else a / b

    # ── Memory ────────────────────────────────────────────────────────────────

    def _mem_plus(self):   self.memory += float(self.cur) or 0
    def _mem_minus(self):  self.memory -= float(self.cur) or 0
    def _mem_store(self):  self.memory = float(self.cur) or 0
    def _mem_clear(self):  self.memory = 0
    def _mem_recall(self):
        self.cur = str(self.memory)
        self._set_disp(format_num(self.memory))
        self.just_evaled = True

    # ── Kombinatorika kalkulasi ───────────────────────────────────────────────

    def _calc_faktorial(self):
        self._set_err("")
        try:
            n = int(self.inputs["inp-n"].text())
        except ValueError:
            self._set_err("n harus bilangan bulat ≥ 0."); return
        if n < 0:
            self._set_err("n harus bilangan bulat ≥ 0."); return

        result = fact(n)
        self._set_disp(str(result))
        self._set_expr(f"{n}! =")

        steps = "<b>Rumus:</b> n! = 1 × 2 × ... × n<br>"
        if n <= 12:
            acc = 1
            for i in range(1, n + 1):
                acc *= i
                seq = " × ".join(str(j) for j in range(1, i + 1))
                steps += f"{seq} = {acc}<br>"
        else:
            mid = n // 2
            a1 = fact(mid)
            a2 = 1
            for i in range(mid + 1, n + 1):
                a2 *= i
            steps += f"1 × ... × {mid} = {a1}<br>"
            steps += f"{mid+1} × ... × {n} = {a2}<br>"
            steps += f"{a1} × {a2}<br>"
        steps += f"<span style='color:#1a7a3c;font-weight:600;'>{n}! = {result}</span>"
        self._show_step(steps)

    def _calc_permutasi(self):
        self._set_err("")
        try:
            n = int(self.inputs["inp-n"].text())
            r = int(self.inputs["inp-r"].text())
        except ValueError:
            self._set_err("Masukkan nilai n dan r yang valid."); return
        if n < 1:
            self._set_err("n harus bilangan bulat > 0."); return
        if r < 0 or r >= n:
            self._set_err(f"r harus 0 – {n-1} (r tidak boleh ≥ n)."); return

        res = perm(n, r)
        fn = fact(n); fnr = fact(n - r)
        self._set_disp(str(res))
        self._set_expr(f"P({n},{r}) =")
        steps = (
            f"<b>Rumus:</b> P(n,r) = n! / (n−r)!<br>"
            f"= {n}! / {n-r}!<br>"
            f"= {fn} / {fnr}<br>"
            f"<span style='color:#1a7a3c;font-weight:600;'>P({n},{r}) = {res}</span>"
        )
        self._show_step(steps)

    def _calc_kombinasi(self):
        self._set_err("")
        try:
            n = int(self.inputs["inp-n"].text())
            r = int(self.inputs["inp-r"].text())
        except ValueError:
            self._set_err("Masukkan nilai n dan r yang valid."); return
        if n < 1:
            self._set_err("n harus bilangan bulat > 0."); return
        if r < 0 or r >= n:
            self._set_err(f"r harus 0 – {n-1} (r tidak boleh ≥ n)."); return

        rr = min(r, n - r)
        res = comb(n, r)
        self._set_disp(str(res))
        self._set_expr(f"C({n},{r}) =")
        steps = (
            f"<b>Rumus:</b> C(n,r) = n! / (r! × (n−r)!)<br>"
            f"Optimasi: r = min({r},{n-r}) = {rr}<br>"
            f"Hitung iteratif C({n},{rr})<br>"
            f"<span style='color:#1a7a3c;font-weight:600;'>C({n},{r}) = {res}</span>"
        )
        self._show_step(steps)

    def _calc_peluang(self):
        self._set_err("")
        try:
            N = int(self.inputs["inp-N"].text())
            K = int(self.inputs["inp-K"].text())
            r = int(self.inputs["inp-r"].text())
            k = int(self.inputs["inp-k"].text())
        except ValueError:
            self._set_err("Masukkan semua nilai dengan benar."); return

        if N < 2:
            self._set_err("N harus ≥ 2."); return
        if K < 1 or K >= N:
            self._set_err(f"K harus 1 – {N-1}."); return
        if r < 1 or r >= N:
            self._set_err(f"r harus 1 – {N-1} (r tidak boleh ≥ N)."); return
        maxk = min(K, r)
        if k < 0 or k > maxk:
            self._set_err(f"k harus 0 – {maxk}."); return

        ck = comb(K, k)
        cnk = comb(N - K, r - k)
        ct = comb(N, r)

        if ck < 0 or cnk < 0 or ct <= 0:
            self._set_err("Kombinasi tidak valid."); return

        fav = ck * cnk
        g = gcd(fav, ct)
        sn, sd = fav // g, ct // g
        pct_val = fav / ct * 100

        self._set_disp(f"{pct_val:.4f}%")
        self._set_expr(f"P(k={k}|N={N},K={K},r={r}) =")
        steps = (
            f"<b>Rumus:</b> P = C(K,k)×C(N−K,r−k) / C(N,r)<br>"
            f"= C({K},{k})×C({N-K},{r-k}) / C({N},{r})<br>"
            f"= {ck} × {cnk} / {ct}<br>"
            f"= {fav} / {ct}<br>"
            f"Pecahan: {sn}/{sd}<br>"
            f"<span style='color:#1a7a3c;font-weight:600;'>{pct_val:.4f}%</span>"
        )
        self._show_step(steps)


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = KalkulatorKombinatorika()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
