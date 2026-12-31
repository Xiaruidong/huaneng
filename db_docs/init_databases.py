# -*- coding: utf-8 -*-
"""从两个 Excel 数据集建库入库：
  pv_carbon_accounting            光伏发电碳排放核算基础数据库
  pv_reflection_quantification    光伏发电反射量化基础数据库
每个 sheet 对应一张表（表名=sheet名，列名=sheet表头），数值列自动识别为 DOUBLE。
用法：python init_databases.py  （可加 --drop 先删旧库）
"""
import sys, re
from openpyxl import load_workbook
import pymysql

DB_CONF = dict(host='127.0.0.1', user='root', password='', charset='utf8mb4')

WORKBOOKS = {
    'pv_carbon_accounting': r"D:\华能\光伏发电碳排放核算基础数据库_数据集.xlsx",
    'pv_reflection_quantification': r"D:\华能\光伏发电反射量化基础数据库_数据集.xlsx",
}
SKIP_SHEETS = {'00_说明'}


def is_num(v):
    if v is None or isinstance(v, bool):
        return False
    if isinstance(v, (int, float)):
        return True
    return bool(re.fullmatch(r'-?\d+(\.\d+)?', str(v).strip()))


def col_name(h, used):
    name = str(h).strip() if h is not None else 'col'
    name = name.replace('%', 'pct')
    name = re.sub(r'[/（）()·,，。\s]+', '_', name)[:60]
    if not name or name[0].isdigit():
        name = 'c_' + name
    base, i = name, 2
    while name in used:
        name = f'{base}_{i}'; i += 1
    used.add(name)
    return name


def import_workbook(conn, db, path, drop=False):
    wb = load_workbook(path, data_only=True)
    with conn.cursor() as cur:
        if drop:
            cur.execute(f"DROP DATABASE IF EXISTS `{db}`")
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cur.execute(f"USE `{db}`")
        total = 0
        for ws in wb.worksheets:
            if ws.title in SKIP_SHEETS or ws.max_row < 5:
                continue
            headers = [ws.cell(row=4, column=c).value for c in range(2, ws.max_column + 1)]
            headers = [h for h in headers if h is not None]
            ncol = len(headers)
            if ncol == 0:
                continue
            # 收集数据行（跳过末尾注释行：B列以"口径：/来源：/基准期"开头的合并行）
            rows = []
            for r in range(5, ws.max_row + 1):
                vals = [ws.cell(row=r, column=2 + k).value for k in range(ncol)]
                b0 = str(vals[0]) if vals[0] is not None else ''
                if not any(v is not None for v in vals):
                    continue
                if re.match(r'^(口径|来源|基准期|60°|逐年)', b0):
                    continue
                rows.append(vals)
            if not rows:
                continue
            used = set()
            cols = [col_name(h, used) for h in headers]
            # 数值列判定
            numeric = []
            for k in range(ncol):
                vals = [r[k] for r in rows]
                nonnull = [v for v in vals if v is not None]
                numeric.append(bool(nonnull) and all(is_num(v) for v in nonnull))
            table = ws.title
            defs = ', '.join(f'`{c}` ' + ('DOUBLE' if numeric[k] else 'VARCHAR(500)') for k, c in enumerate(cols))
            cur.execute(f'DROP TABLE IF EXISTS `{table}`')
            cur.execute(f'CREATE TABLE `{table}` (id INT PRIMARY KEY AUTO_INCREMENT, {defs})')
            ph = ', '.join(['%s'] * ncol)
            collist = ', '.join(f'`{c}`' for c in cols)
            for r in rows:
                vals = [float(v) if numeric[k] and v is not None else (None if v is None else str(v)[:500])
                        for k, v in enumerate(r)]
                cur.execute(f'INSERT INTO `{table}` ({collist}) VALUES ({ph})', vals)
            total += len(rows)
            print(f'  {table}: {len(rows)} 行 x {ncol} 列')
        conn.commit()
        print(f'{db} 合计导入 {total} 行')


def main():
    drop = '--drop' in sys.argv
    conn = pymysql.connect(**DB_CONF)
    for db, path in WORKBOOKS.items():
        print(f'== {db} ==')
        import_workbook(conn, db, path, drop=drop)
    # 校验
    with conn.cursor() as cur:
        for db in WORKBOOKS:
            cur.execute(f"SELECT COUNT(*), SUM(TABLE_ROWS) FROM information_schema.TABLES WHERE TABLE_SCHEMA='{db}'")
            n_tab, n_row = cur.fetchone()
            print(f'校验 {db}: {n_tab} 张表, 约 {n_row} 行')
    conn.close()


if __name__ == '__main__':
    main()
