import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from collections import defaultdict

class BRPApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BRP 批量物料需求计算工具")
        self.root.geometry("800x600")

        # 存储BOM数据
        self.bom_data = dict()
        # 存储BRP运算结果
        self.brp_result = defaultdict(float)

        # ========== 界面布局 ==========
        # 1. 导入BOM区域
        frame1 = ttk.LabelFrame(root, text="1. 导入BOM文件(Excel)")
        frame1.place(x=20, y=20, width=760, height=80)
        ttk.Button(frame1, text="选择Excel BOM文件", command=self.load_bom).place(x=30, y=25)
        self.bom_label = ttk.Label(frame1, text="未导入文件")
        self.bom_label.place(x=150, y=28)

        # 2. 运算参数区域
        frame2 = ttk.LabelFrame(root, text="2. BRP运算参数设置")
        frame2.place(x=20, y=110, width=760, height=100)
        ttk.Label(frame2, text="成品名称/编码：").place(x=30, y=30)
        self.product_entry = ttk.Entry(frame2, width=30)
        self.product_entry.place(x=130, y=30)

        ttk.Label(frame2, text="生产数量：").place(x=300, y=30)
        self.qty_entry = ttk.Entry(frame2, width=15)
        self.qty_entry.place(x=380, y=30)

        ttk.Button(frame2, text="开始BRP运算", command=self.run_brp).place(x=520, y=25)

        # 3. 结果展示区域
        frame3 = ttk.LabelFrame(root, text="3. BRP运算结果（物料毛需求）")
        frame3.place(x=20, y=220, width=760, height=280)

        # 表格
        self.tree = ttk.Treeview(frame3, columns=("material", "require"), show="headings")
        self.tree.heading("material", text="物料名称/编码")
        self.tree.heading("require", text="毛需求数量")
        self.tree.column("material", width=380)
        self.tree.column("require", width=150)
        self.tree.place(x=10, y=10, width=740, height=220)

        # 滚动条
        scroll = ttk.Scrollbar(frame3, orient=tk.VERTICAL, command=self.tree.yview)
        scroll.place(x=750, y=10, height=220)
        self.tree.configure(yscrollcommand=scroll.set)

        # 4. 导出按钮
        frame4 = ttk.Frame(root)
        frame4.place(x=20, y=510, width=760, height=60)
        ttk.Button(frame4, text="导出结果到Excel", command=self.export_excel).place(x=300, y=10)

    # ========== 导入Excel BOM ==========
    def load_bom(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel文件", "*.xlsx;*.xls")])
        if not file_path:
            return
        try:
            df = pd.read_excel(file_path)
            # BOM格式要求：三列 父件、子件、用量、损耗
            self.bom_data.clear()
            for _, row in df.iterrows():
                parent = str(row["父件"]).strip()
                child = str(row["子件"]).strip()
                usage = float(row["用量"])
                scrap = float(row.get("损耗", 0))

                if parent not in self.bom_data:
                    self.bom_data[parent] = []
                self.bom_data[parent].append({
                    "code": child,
                    "usage": usage,
                    "scrap": scrap
                })
            self.bom_label.config(text=f"已导入：{file_path.split('/')[-1]}")
            messagebox.showinfo("提示", "BOM导入成功！")
        except Exception as e:
            messagebox.showerror("错误", f"导入失败：{str(e)}")

    # ========== BRP核心递归运算 ==========
    def brp_explode(self, item_code, required_qty):
        if item_code not in self.bom_data:
            self.brp_result[item_code] += required_qty
            return
        for comp in self.bom_data[item_code]:
            comp_code = comp["code"]
            usage = comp["usage"]
            scrap = comp["scrap"]
            real_qty = required_qty * usage * (1 + scrap)
            self.brp_explode(comp_code, real_qty)

    # ========== 执行BRP运算 ==========
    def run_brp(self):
        product = self.product_entry.get().strip()
        qty_str = self.qty_entry.get().strip()
        if not product or not qty_str:
            messagebox.showwarning("警告", "请输入成品和生产数量！")
            return
        try:
            produce_qty = float(qty_str)
        except:
            messagebox.showerror("错误", "生产数量必须是数字！")
            return
        if not self.bom_data:
            messagebox.showwarning("警告", "请先导入BOM文件！")
            return

        # 清空旧数据
        self.brp_result.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 执行BRP展开
        self.brp_explode(product, produce_qty)

        # 刷新表格
        for mat, qty in self.brp_result.items():
            self.tree.insert("", tk.END, values=(mat, round(qty, 2)))
        messagebox.showinfo("完成", "BRP运算结束！")

    # ========== 导出Excel ==========
    def export_excel(self):
        if not self.brp_result:
            messagebox.showwarning("警告", "暂无运算结果！")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx")]
        )
        if not file_path:
            return
        try:
            df = pd.DataFrame(list(self.brp_result.items()), columns=["物料编码", "毛需求数量"])
            df.to_excel(file_path, index=False)
            messagebox.showinfo("提示", "导出成功！")
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

# ========== 程序入口 ==========
if __name__ == "__main__":
    root = tk.Tk()
    app = BRPApp(root)
    root.mainloop()