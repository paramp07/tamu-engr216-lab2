"""Show result tables in a pop-up draggable GUI window using Tkinter.

Usage:
    python show_tables_gui.py

If the results CSVs don't exist, this script will call `make_tables.main()` to
generate them first.
"""
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    import pandas as pd
except Exception as e:
    print("Pandas is required for this GUI. Install with: pip install pandas")
    raise

# Paths
ROOT = os.path.dirname(__file__)
RESULTS_DIR = os.path.join(ROOT, "results")
T1_CSV = os.path.join(RESULTS_DIR, "experimental_trials_summary.csv")
T2_CSV = os.path.join(RESULTS_DIR, "final_results_comparison.csv")


def ensure_tables_exist():
    """If CSVs missing, call make_tables.py main() to generate them."""
    missing = [p for p in (T1_CSV, T2_CSV) if not os.path.exists(p)]
    if not missing:
        return

    # Try to generate by importing make_tables and running main()
    try:
        sys.path.insert(0, ROOT)
        import tables.make_tables as make_tables
        make_tables.main()
    except Exception as e:
        messagebox.showerror("Error", f"Could not generate tables: {e}")
        raise


def load_table(path):
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def tree_from_df(parent, df):
    """Create a Treeview widget from a DataFrame and return the Treeview."""
    cols = list(df.columns)
    tv = ttk.Treeview(parent, columns=cols, show='headings')

    for c in cols:
        tv.heading(c, text=c)
        # set a reasonable width
        tv.column(c, width=max(80, min(300, len(c) * 10)), anchor='center')

    # insert rows
    for _, row in df.iterrows():
        vals = []
        for c in cols:
            v = row[c]
            # format floats nicely
            if pd.isna(v):
                vals.append("")
            elif isinstance(v, float):
                vals.append(f"{v:.4f}")
            else:
                vals.append(str(v))
        tv.insert('', 'end', values=vals)

    return tv


def save_table(df):
    p = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')])
    if not p:
        return
    df.to_csv(p, index=False)
    messagebox.showinfo('Saved', f'Saved table to: {p}')


def make_tab(notebook, title, df):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text=title)

    # Toolbar
    toolbar = ttk.Frame(frame)
    toolbar.pack(fill='x', padx=6, pady=6)
    btn_save = ttk.Button(toolbar, text='Save CSV', command=lambda: save_table(df))
    btn_save.pack(side='left')

    # Tree
    container = ttk.Frame(frame)
    container.pack(fill='both', expand=True, padx=6, pady=(0,6))
    tv = tree_from_df(container, df)
    tv.pack(side='left', fill='both', expand=True)

    # Scrollbars
    vs = ttk.Scrollbar(container, orient='vertical', command=tv.yview)
    vs.pack(side='right', fill='y')
    tv.configure(yscrollcommand=vs.set)

    hs = ttk.Scrollbar(frame, orient='horizontal', command=tv.xview)
    hs.pack(fill='x')
    tv.configure(xscrollcommand=hs.set)

    return frame


def main():
    ensure_tables_exist()

    df1 = load_table(T1_CSV)
    df2 = load_table(T2_CSV)

    root = tk.Tk()
    root.title('Experiment Tables')
    root.geometry('900x600')

    # Notebook with two tabs
    nb = ttk.Notebook(root)
    nb.pack(fill='both', expand=True)

    make_tab(nb, 'Experimental Trials Summary', df1)
    make_tab(nb, 'Final Results & Comparison', df2)

    # Make window draggable/resizable by default (OS provides drag)
    root.mainloop()


if __name__ == '__main__':
    main()
