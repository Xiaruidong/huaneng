# -*- coding: utf-8 -*-
"""SRM 2026 集成软件后端服务
光伏发电碳排放核算 / 光伏发电反射量化 —— 数据查询 + 计算引擎
端口 8002，连接本机 MySQL 的 pv_carbon_accounting / pv_reflection_quantification 两库
"""
import math
import pymysql
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List

DB = dict(host='127.0.0.1', user='root', password='', charset='utf8mb4')
DBS = {'carbon': 'pv_carbon_accounting', 'reflection': 'pv_reflection_quantification'}

app = FastAPI(title='SRM 2026 PV Software API', version='1.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])


def conn_db(db):
    key = DBS.get(db)
    if not key:
        raise HTTPException(404, f'unknown db: {db}')
    return pymysql.connect(database=key, cursorclass=pymysql.cursors.DictCursor, **DB)


# ---------------- 数据查询 ----------------
@app.get('/api/{db}/tables')
def tables(db: str):
    with conn_db(db) as c, c.cursor() as cur:
        cur.execute("SELECT TABLE_NAME name, TABLE_ROWS n FROM information_schema.TABLES "
                    "WHERE TABLE_SCHEMA=%s ORDER BY TABLE_NAME", (DBS[db],))
        return {'tables': cur.fetchall()}


@app.get('/api/{db}/table/{table}')
def table_data(db: str, table: str, page: int = 1, size: int = 50, q: str = ''):
    safe = ''.join(ch for ch in table if ch.isalnum() or ch == '_')
    with conn_db(db) as c, c.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) n FROM `{safe}`")
        total = cur.fetchone()['n']
        if q:
            cur.execute(f"SHOW COLUMNS FROM `{safe}`")
            cols = [r['Field'] for r in cur.fetchall()]
            where = ' OR '.join(f'`{col}` LIKE %s' for col in cols)
            args = [f'%{q}%'] * len(cols)
            cur.execute(f'SELECT COUNT(*) n FROM `{safe}` WHERE {where}', args)
            total = cur.fetchone()['n']
        else:
            where, args = '', []
        cur.execute(f'SHOW COLUMNS FROM `{safe}`')
        cols = [r['Field'] for r in cur.fetchall()]
        cur.execute(f'SELECT * FROM `{safe}` ' + (f'WHERE {where} ' if where else '') +
                    f'LIMIT %s OFFSET %s', args + [size, (page - 1) * size])
        rows = cur.fetchall()
        return {'columns': cols, 'rows': rows, 'total': total, 'page': page, 'size': size}


# ---------------- 碳排放核算计算器 ----------------
class CarbonInput(BaseModel):
    # 电站参数
    capacity_kwp: float = 1000.0        # 装机
    hours: float = 1500.0               # 首年等效利用小时
    pr: float = 0.82                    # 性能比
    years: int = 25                     # 运行年限
    deg: float = 0.0055                 # 年衰减率
    # 单位装机隐含碳（kgCO2/kW，默认取 NB/T 算例 2081）
    embodied_kg_per_kw: float = 2081.0
    # 阶段占比（默认 NB/T 附录C 算例）
    stage_ratio: List[float] = [0.0012, 0.5234, 0.0061, 0.0106, 0.4442, 0.0145]
    grid_ef: float = 0.5306             # 全国平均因子 kgCO2/kWh
    om_om: float = 0.9531               # 区域 OM tCO2/MWh
    om_bm: float = 0.3095               # 区域 BM tCO2/MWh
    w_om: float = 0.5                   # CCER 权重（风光默认 0.5/0.5）
    w_bm: float = 0.5
    self_use_pct: float = 0.5           # 站用电率 %


@app.post('/api/carbon/calc')
def carbon_calc(x: CarbonInput):
    stages = ['项目立项', '设备获取', '设备运输', '项目建设', '运行运维', '回收处置']
    ratios = x.stage_ratio if abs(sum(x.stage_ratio) - 1) < 0.01 else [r / sum(x.stage_ratio) for r in x.stage_ratio]
    E_total_t = x.embodied_kg_per_kw * x.capacity_kwp / 1000.0        # tCO2
    stages_t = {st: round(E_total_t * r, 2) for st, r in zip(stages, ratios)}
    # 发电量（衰减等比求和）
    e1 = x.capacity_kwp * x.hours * x.pr / 1000.0                     # 首年 MWh
    life_mwh = e1 * (1 - (1 - x.deg) ** x.years) / x.deg
    cfp_kwh = (E_total_t * 1000) / (life_mwh * 1000) * 1000           # gCO2/kWh
    # 减排量：电网平均因子口径
    self_mwh = life_mwh * x.self_use_pct / 100
    er_avg_t = (life_mwh - self_mwh) * x.grid_ef
    # 减排量：CCER 组合边际口径
    cm = x.w_om * x.om_om + x.w_bm * x.om_bm
    er_ccer_t = (life_mwh - self_mwh) * cm
    # 年均
    y_gen = life_mwh / x.years
    return {
        'E_total_t': round(E_total_t, 2),
        'stages_t': stages_t,
        'CEI_kg_per_kw': round(x.embodied_kg_per_kw, 2),
        'life_gen_mwh': round(life_mwh, 1),
        'annual_gen_mwh': round(y_gen, 1),
        'cfp_g_per_kwh': round(cfp_kwh, 2),
        'epbt_note': '能量回收期需一次能耗清单（MJ 因子），见方法文档',
        'er_avg_t': round(er_avg_t, 1),
        'er_ccer_t': round(er_ccer_t, 1),
        'er_avg_annual_t': round(er_avg_t / x.years, 2),
        'cm_t_per_mwh': round(cm, 4),
        'method': 'NB/T 11905—2025 六阶段因子法 + 度电碳足迹 = 隐含碳÷寿命发电量；'
                  '减排量双口径：电网平均因子法与 CCER 组合边际法（风光 w=0.5/0.5）',
    }


# ---------------- 反射量化计算器 ----------------
class ReflectionInput(BaseModel):
    area_wan_km2: float = 100.0         # 覆盖面积（万km²）
    alpha_pv: float = 0.60              # 光伏组件反照率（HR-PV）
    alpha_ground: float = 0.25          # 原地表反照率（半干旱荒漠）
    gcr: float = 0.40                   # 间隙比
    sensitivity: float = 0.5            # ∂αp/∂αs（全天空默认0.5）
    b_olr: float = 2.0                  # W/m²/K
    s0: float = 1361.0
    # 发电
    efficiency: float = 0.20
    irradiation: float = 1650.0         # kWh/m²/yr
    pr: float = 0.75
    # 碳减排耦合
    grid_ef: float = 0.5306             # kgCO2/kWh


@app.post('/api/reflection/calc')
def reflection_calc(x: ReflectionInput):
    EARTH_AREA = 5.1e14                 # m²
    area_m2 = x.area_wan_km2 * 1e10
    f = area_m2 / EARTH_AREA
    alpha_eff = x.gcr * x.alpha_pv + (1 - x.gcr) * x.alpha_ground
    d_alpha = alpha_eff - x.alpha_ground
    dF_local = -(x.s0 / 4) * x.sensitivity * d_alpha            # W/m²（局地，无面积稀释）
    dF_global = f * dF_local                                    # W/m²（全球平均）
    lam = 1.0 / x.b_olr                                         # K/(W/m²)
    dT_global = lam * dF_global
    dT_local_estimate = lam * dF_local                          # 局地平衡温升量级
    # 发电与碳减排（Nemet 净气候账框架）
    gen_kwh = area_m2 * x.irradiation * x.efficiency * x.pr
    co2_t = gen_kwh * x.grid_ef / 1000
    # 强迫效率
    fe = dF_global / area_m2 if area_m2 else 0
    return {
        'alpha_eff': round(alpha_eff, 4),
        'd_alpha': round(d_alpha, 4),
        'area_ratio_pct': round(f * 100, 6),
        'dF_local': round(dF_local, 3),
        'dF_global': round(dF_global, 4),
        'forcing_efficiency_w_per_m2': '%.3e' % fe,
        'lambda': round(lam, 3),
        'dT_global_c': round(dT_global, 4),
        'dT_local_c': round(dT_local_estimate, 2),
        'annual_gen_kwh': gen_kwh,
        'annual_co2_reduction_t': round(co2_t, 0),
        'tau_years': round(2.1e8 / x.b_olr / 3.156e7, 1),
        'method': 'ΔF = -(S₀/4)·(∂αp/∂αs)·Δαs；全球项乘面积分数 f；ΔT=λ·ΔF（λ=1/B）；'
                  '等效反照率 α_eff = GCR·α_pv+(1-GCR)·α_ground；Nemet 2009 净气候账框架',
    }


@app.get('/')
def root():
    return {'service': 'SRM 2026 PV Software API', 'port': 8002,
            'databases': DBS,
            'endpoints': ['/api/{db}/tables', '/api/{db}/table/{name}',
                          '/api/carbon/calc', '/api/reflection/calc']}


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8002)
