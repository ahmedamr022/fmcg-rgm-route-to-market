"""
Realistic FMCG Beverage Bottling & Distribution Data Generator
Simulates 24 months (Jan 2025 - Dec 2026) of B2B Route-to-Market transactions
with realistic seasonality (Summer & Ramadan), Price-Pack-Mix dynamics,
Trade Promotion uplift/margin leakage, and authentic DMS/ERP data dirtiness.
"""

from __future__ import annotations

import os
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20260417
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = Path(r"D:\Projects\fmcg-rgm-route-to-market")
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def build_skus() -> pd.DataFrame:
    # Unit Case (UC) = standard 5.678 liters (24 x 8oz equivalent in beverage industry)
    # List_Price_EGP is per Physical Case; UC_Factor converts Physical Cases -> Unit Cases
    skus = [
        # Sparkling Classic (Cola / Lemon-Lime / Orange)
        ("SKU-101", "SparkCola Original Can 330ml x24", "Sparkling", "SparkCola", "Can 330ml", "Single-Serve", "IC", 1.395, 295.0, 158.0, True),
        ("SKU-102", "SparkCola Original PET 250ml x24", "Sparkling", "SparkCola", "PET 250ml", "Single-Serve", "IC", 1.057, 235.0, 128.0, True),
        ("SKU-103", "SparkCola Original RGB 250ml x24", "Sparkling", "SparkCola", "RGB 250ml", "Single-Serve", "IC", 1.057, 195.0, 102.0, True),
        ("SKU-104", "SparkCola Original PET 1L x12", "Sparkling", "SparkCola", "PET 1L", "Multi-Serve", "FC", 2.113, 315.0, 198.0, True),
        ("SKU-105", "SparkCola Original PET 2L x6", "Sparkling", "SparkCola", "PET 2L", "Multi-Serve", "FC", 2.113, 285.0, 186.0, True),
        # Zero Sugar portfolio (strategic RGM growth pillar)
        ("SKU-106", "SparkCola Zero Can 330ml x24", "Sparkling Zero", "SparkCola Zero", "Can 330ml", "Single-Serve", "IC", 1.395, 305.0, 154.0, True),
        ("SKU-107", "SparkCola Zero PET 330ml x24", "Sparkling Zero", "SparkCola Zero", "PET 330ml", "Single-Serve", "IC", 1.395, 280.0, 145.0, True),
        ("SKU-108", "SparkCola Zero PET 1.5L x6", "Sparkling Zero", "SparkCola Zero", "PET 1.5L", "Multi-Serve", "FC", 1.585, 240.0, 146.0, True),
        # Flavors (Citrus / Orange)
        ("SKU-201", "CitrusTwist Can 330ml x24", "Sparkling", "CitrusTwist", "Can 330ml", "Single-Serve", "IC", 1.395, 290.0, 156.0, True),
        ("SKU-202", "CitrusTwist PET 1L x12", "Sparkling", "CitrusTwist", "PET 1L", "Multi-Serve", "FC", 2.113, 308.0, 195.0, True),
        ("SKU-203", "CitrusTwist PET 2L x6", "Sparkling", "CitrusTwist", "PET 2L", "Multi-Serve", "FC", 2.113, 278.0, 182.0, True),
        ("SKU-204", "SunOrange Can 330ml x24", "Sparkling", "SunOrange", "Can 330ml", "Single-Serve", "IC", 1.395, 288.0, 155.0, True),
        ("SKU-205", "SunOrange PET 1.5L x6", "Sparkling", "SunOrange", "PET 1.5L", "Multi-Serve", "FC", 1.585, 228.0, 144.0, True),
        ("SKU-206", "CitrusTwist Zero Can 330ml x24", "Sparkling Zero", "CitrusTwist Zero", "Can 330ml", "Single-Serve", "IC", 1.395, 300.0, 152.0, True),
        # Water
        ("SKU-301", "PureSpring Still PET 600ml x20", "Water", "PureSpring", "PET 600ml", "Single-Serve", "IC", 2.113, 125.0, 68.0, True),
        ("SKU-302", "PureSpring Still PET 1.5L x12", "Water", "PureSpring", "PET 1.5L", "Multi-Serve", "FC", 3.170, 145.0, 88.0, True),
        ("SKU-303", "PureSpring Sparkling Glass 330ml x24", "Water", "PureSpring", "RGB 330ml", "Single-Serve", "IC", 1.395, 340.0, 165.0, True),
        # Juices & Nectars
        ("SKU-401", "OasisBite Mango Tetra 250ml x24", "Juice", "OasisBite", "Tetra 250ml", "Single-Serve", "IC", 1.057, 265.0, 148.0, True),
        ("SKU-402", "OasisBite Guava Tetra 1L x12", "Juice", "OasisBite", "Tetra 1L", "Multi-Serve", "FC", 2.113, 395.0, 245.0, True),
        ("SKU-403", "OasisBite Apple Tetra 1L x12", "Juice", "OasisBite", "Tetra 1L", "Multi-Serve", "FC", 2.113, 405.0, 252.0, True),
        ("SKU-404", "OasisBite Orange PET 300ml x12", "Juice", "OasisBite", "PET 300ml", "Single-Serve", "IC", 0.634, 195.0, 108.0, True),
        # Energy & RTD Tea (High Margin IC)
        ("SKU-501", "VoltRush Original Can 250ml x24", "Energy", "VoltRush", "Can 250ml", "Single-Serve", "IC", 1.057, 560.0, 275.0, True),
        ("SKU-502", "VoltRush SugarFree Can 250ml x24", "Energy", "VoltRush", "Can 250ml", "Single-Serve", "IC", 1.057, 565.0, 272.0, True),
        ("SKU-601", "ZenLeaf Peach Iced Tea Can 330ml x24", "RTD Tea", "ZenLeaf", "Can 330ml", "Single-Serve", "IC", 1.395, 360.0, 185.0, True),
        ("SKU-602", "ZenLeaf Lemon Iced Tea PET 500ml x12", "RTD Tea", "ZenLeaf", "PET 500ml", "Single-Serve", "IC", 1.057, 255.0, 136.0, True),
        # Discontinued / legacy SKU for realism
        ("SKU-199", "SparkCola Classic PET 500ml x12", "Sparkling", "SparkCola", "PET 500ml", "Single-Serve", "IC", 1.057, 180.0, 105.0, False),
    ]
    df = pd.DataFrame(
        skus,
        columns=[
            "SKU_ID",
            "SKU_Name",
            "Category",
            "Brand",
            "Pack_Type",
            "Pack_Group",
            "Consumption_Occasion",
            "UC_Factor",
            "List_Price_EGP",
            "Unit_COGS_EGP",
            "Is_Active",
        ],
    )
    return df


def make_dirty_skus(df_clean: pd.DataFrame) -> pd.DataFrame:
    df = df_clean.copy()
    # Add realistic messy casing and whitespace
    df.loc[df.index[::4], "SKU_Name"] = "  " + df.loc[df.index[::4], "SKU_Name"] + " "
    df.loc[df.index[::5], "Pack_Type"] = df.loc[df.index[::5], "Pack_Type"].str.lower()
    df.loc[df.index[::6], "Category"] = df.loc[df.index[::6], "Category"].str.upper()
    df["Is_Active"] = df["Is_Active"].map({True: "Yes", False: "No"})
    df.loc[2, "Is_Active"] = "Y"
    return df


def build_outlets() -> pd.DataFrame:
    regions = {
        "Greater Cairo": {
            "cities": ["Nasr City", "Maadi", "6th of October", "New Cairo", "Shubra", "Heliopolis", "Dokki"],
            "weight": 0.42,
        },
        "Alexandria": {
            "cities": ["Smouha", "Sidi Gaber", "Montaza", "Agami", "Borg El Arab"],
            "weight": 0.19,
        },
        "Delta": {
            "cities": ["Mansoura", "Tanta", "Zagazig", "Damanhour", "Damietta"],
            "weight": 0.21,
        },
        "Canal": {
            "cities": ["Ismailia", "Port Said", "Suez"],
            "weight": 0.08,
        },
        "Upper Egypt": {
            "cities": ["Asyut", "Minya", "Luxor", "Sohag", "Aswan"],
            "weight": 0.10,
        },
    }

    mt_chains = ["NileMart", "HyperDelta", "MetroPlus", "FreshBasket", "ElBaraka Market", "CityPlaza Market"]
    tt_prefixes = ["Kiosk", "Mini Market", "Super", "Corner Store", "El-Nour", "El-Amal", "El-Fagr", "El-Salam", "Al-Ahram", "Tiba"]
    horeca_names = ["Cafe", "Bistro", "Grill", "Roastery", "Lounge", "Koshary & Grill", "Seafood", "Clubhouse", "Bakery & Cafe"]
    ws_names = ["United Beverage Supply", "Al-Fath Wholesale", "Delta Trading", "Nile Valley Distributors", "Al-Mottaheda"]

    # Channel share of outlets: Traditional Trade has most outlets (~58%), HoReCa (~22%), Modern Trade (~13%), Wholesale (~7%)
    channel_specs = [
        ("Traditional Trade", 230),
        ("HoReCa", 88),
        ("Modern Trade", 52),
        ("Wholesale", 30),
    ]

    region_names = list(regions.keys())
    region_weights = [regions[r]["weight"] for r in region_names]

    rows = []
    oid = 1001
    rep_pool = {
        "Greater Cairo": ["REP-C01", "REP-C02", "REP-C03", "REP-C04", "REP-C05"],
        "Alexandria": ["REP-A01", "REP-A02", "REP-A03"],
        "Delta": ["REP-D01", "REP-D02", "REP-D03"],
        "Canal": ["REP-N01", "REP-N02"],
        "Upper Egypt": ["REP-U01", "REP-U02"],
    }

    for channel, count in channel_specs:
        for i in range(count):
            region = random.choices(region_names, weights=region_weights, k=1)[0]
            city = random.choice(regions[region]["cities"])
            rep = random.choice(rep_pool[region])

            if channel == "Modern Trade":
                chain = random.choice(mt_chains)
                name = f"{chain} - {city} #{(i % 9) + 1}"
                has_cooler = True
                tier = random.choices(["Tier A", "Tier B"], weights=[0.65, 0.35], k=1)[0]
                size_score = np.random.uniform(1.6, 2.8) if tier == "Tier A" else np.random.uniform(0.9, 1.5)
            elif channel == "Wholesale":
                ws = random.choice(ws_names)
                name = f"{ws} ({city})"
                has_cooler = False
                tier = random.choices(["Tier A", "Tier B"], weights=[0.70, 0.30], k=1)[0]
                size_score = np.random.uniform(1.8, 3.0) if tier == "Tier A" else np.random.uniform(1.0, 1.7)
            elif channel == "HoReCa":
                suf = random.choice(horeca_names)
                name = f"{city} {suf} {i+1}"
                has_cooler = random.random() < 0.78
                tier = random.choices(["Tier A", "Tier B", "Tier C"], weights=[0.28, 0.45, 0.27], k=1)[0]
                size_score = {"Tier A": 1.65, "Tier B": 0.95, "Tier C": 0.45}[tier] * np.random.uniform(0.85, 1.2)
            else:  # Traditional Trade
                pre = random.choice(tt_prefixes)
                name = f"{pre} {city} {i+1}"
                has_cooler = random.random() < 0.52
                tier = random.choices(["Tier A", "Tier B", "Tier C"], weights=[0.18, 0.38, 0.44], k=1)[0]
                size_score = {"Tier A": 1.55, "Tier B": 0.75, "Tier C": 0.30}[tier] * np.random.uniform(0.8, 1.2)

            onboard_date = date(2022, 1, 1) + timedelta(days=random.randint(0, 1050))
            if random.random() < 0.08:
                # Some outlets onboarded in 2025/2026
                onboard_date = date(2025, 1, 1) + timedelta(days=random.randint(0, 480))

            rows.append(
                {
                    "Outlet_ID": f"OUT-{oid}",
                    "Outlet_Name": name,
                    "Channel": channel,
                    "Region": region,
                    "City": city,
                    "Assigned_Tier": tier,
                    "Has_Company_Cooler": has_cooler,
                    "Sales_Rep_ID": rep,
                    "Onboarded_Date": onboard_date.strftime("%Y-%m-%d"),
                    "_latent_size": round(size_score, 3),
                }
            )
            oid += 1

    return pd.DataFrame(rows)


def make_dirty_outlets(df_clean: pd.DataFrame) -> pd.DataFrame:
    df = df_clean.drop(columns=["_latent_size"]).copy()
    # Messy casing/spacing
    df.loc[df.index[::7], "Channel"] = df.loc[df.index[::7], "Channel"].str.lower()
    df.loc[df.index[::11], "Channel"] = " " + df.loc[df.index[::11], "Channel"] + "  "
    df.loc[df.index[::9], "Region"] = df.loc[df.index[::9], "Region"].str.upper()
    df.loc[df.index[::13], "City"] = "  " + df.loc[df.index[::13], "City"]
    df["Has_Company_Cooler"] = df["Has_Company_Cooler"].map({True: "Yes", False: "No"})
    df.loc[df.index[::19], "Has_Company_Cooler"] = df.loc[df.index[::19], "Has_Company_Cooler"].map({"Yes": "1", "No": "0"})

    # Add 6 duplicate Outlet_ID records (simulating historical rep transfer)
    dups = df.iloc[[4, 18, 45, 92, 140, 210]].copy()
    dups["Sales_Rep_ID"] = "REP-OLD"
    df = pd.concat([df, dups], ignore_index=True)

    # Add 2 test outlets that should be filtered out in Power Query
    test_rows = pd.DataFrame(
        [
            {
                "Outlet_ID": "TEST-001",
                "Outlet_Name": "INTERNAL TEST OUTLET",
                "Channel": "Modern Trade",
                "Region": "Greater Cairo",
                "City": "Nasr City",
                "Assigned_Tier": "Tier C",
                "Has_Company_Cooler": "No",
                "Sales_Rep_ID": "REP-TEST",
                "Onboarded_Date": "2024-01-01",
            }
        ]
    )
    df = pd.concat([df, test_rows], ignore_index=True)
    return df.sample(frac=1.0, random_state=SEED).reset_index(drop=True)


def build_promotions() -> pd.DataFrame:
    promos = [
        # 2025 Campaigns
        ("PRM-2501", "Ramadan Family Table 2025", "Price Off + Display", "Multi-Serve", "Modern Trade", "2025-02-25", "2025-04-02", 0.19, 980_000, 1.38),
        ("PRM-2502", "Ramadan Kiosk Combo 2025", "Bundle Deal", "Multi-Serve", "Traditional Trade", "2025-02-28", "2025-04-02", 0.09, 320_000, 1.26),
        ("PRM-2503", "Summer Cooler Blitz 2025", "Cooler Activation", "Single-Serve", "Traditional Trade", "2025-05-15", "2025-08-20", 0.07, 540_000, 1.30),
        ("PRM-2504", "HoReCa Ice Cold Summer 2025", "Volume Rebate", "Single-Serve", "HoReCa", "2025-06-01", "2025-09-10", 0.06, 380_000, 1.27),
        ("PRM-2505", "Back to School Juice Pack 2025", "TPR Discount", "All", "Modern Trade", "2025-09-15", "2025-10-20", 0.14, 340_000, 1.19),
        ("PRM-2506", "Q4 Wholesale Stock-Up 2025", "Slab Discount", "Multi-Serve", "Wholesale", "2025-11-01", "2025-12-15", 0.15, 510_000, 1.14),
        # 2026 Campaigns
        ("PRM-2601", "Ramadan Mega Multi-Serve 2026", "Price Off + Endcap", "Multi-Serve", "Modern Trade", "2026-02-12", "2026-03-22", 0.20, 1_120_000, 1.36),
        ("PRM-2602", "Ramadan Neighborhood Push 2026", "Bundle Deal", "Multi-Serve", "Traditional Trade", "2026-02-15", "2026-03-22", 0.09, 350_000, 1.28),
        ("PRM-2603", "Zero Sugar Trial Wave 2026", "Sampling + Co-Display", "Zero Sugar", "Modern Trade", "2026-04-01", "2026-05-31", 0.08, 390_000, 1.35),
        ("PRM-2604", "Summer IC Impulse 2026", "Cooler Activation", "Single-Serve", "Traditional Trade", "2026-05-20", "2026-08-31", 0.07, 620_000, 1.32),
        ("PRM-2605", "HoReCa Patio Refresh 2026", "Glassware + Rebate", "Single-Serve", "HoReCa", "2026-06-01", "2026-09-15", 0.06, 420_000, 1.30),
        ("PRM-2606", "Back to School & Energy 2026", "TPR Discount", "Single-Serve", "Modern Trade", "2026-09-15", "2026-10-25", 0.12, 360_000, 1.22),
        ("PRM-2607", "Q4 Wholesale Volume Push 2026", "Slab Discount", "Multi-Serve", "Wholesale", "2026-11-01", "2026-12-15", 0.16, 560_000, 1.13),
    ]
    return pd.DataFrame(
        promos,
        columns=[
            "Promo_ID",
            "Promo_Name",
            "Mechanic",
            "Target_Segment",
            "Target_Channel",
            "Start_Date",
            "End_Date",
            "Promo_Discount_Pct",
            "Promo_Spend_EGP",
            "_uplift_mult",
        ],
    )


def make_dirty_promotions(df_clean: pd.DataFrame) -> pd.DataFrame:
    df = df_clean.drop(columns=["_uplift_mult"]).copy()
    # Mixed unambiguous date formats
    for idx in [1, 4, 8, 11]:
        dt = datetime.strptime(df.loc[idx, "Start_Date"], "%Y-%m-%d")
        df.loc[idx, "Start_Date"] = dt.strftime("%d-%b-%Y")
    df.loc[2, "Target_Channel"] = " traditional trade "
    df.loc[6, "Target_Channel"] = "MODERN TRADE"
    return df


def seasonality_factor(d: date, channel: str, pack_group: str, category: str) -> float:
    m = d.month
    # Summer heatwave (May - Sep) strongly boosts Single-Serve / IC & Water/Energy
    summer_curve = {
        1: 0.78, 2: 0.84, 3: 0.94, 4: 1.02, 5: 1.16, 6: 1.28,
        7: 1.35, 8: 1.34, 9: 1.14, 10: 0.98, 11: 0.86, 12: 0.82,
    }[m]

    if pack_group == "Single-Serve":
        factor = summer_curve * 1.04
    else:
        factor = 0.88 + (summer_curve - 0.88) * 0.55

    # Ramadan 2025 (~Mar 1 - Mar 30, 2025) & Ramadan 2026 (~Feb 18 - Mar 19, 2026)
    in_ramadan_25 = date(2025, 2, 24) <= d <= date(2025, 3, 30)
    in_ramadan_26 = date(2026, 2, 12) <= d <= date(2026, 3, 21)
    if in_ramadan_25 or in_ramadan_26:
        if pack_group == "Multi-Serve" or category == "Juice":
            factor *= 1.52
        elif channel == "HoReCa":
            factor *= 1.18
        else:
            factor *= 1.06

    # Weekday effect (Egypt: Thu/Fri/Sat peak for retail/HoReCa, Sun-Wed steady)
    wd = d.weekday()  # Mon=0 .. Sun=6
    if wd in (3, 4):  # Thu, Fri
        factor *= 1.18
    elif wd == 5:  # Sat
        factor *= 1.10
    elif wd == 6:  # Sun
        factor *= 0.94

    return factor


def generate_transactions(
    df_skus: pd.DataFrame,
    df_outlets: pd.DataFrame,
    df_promos: pd.DataFrame,
) -> pd.DataFrame:
    active_skus = df_skus[df_skus["Is_Active"]].copy()
    sku_records = active_skus.to_dict("records")
    outlet_records = df_outlets.to_dict("records")
    promo_records = df_promos.to_dict("records")

    # Pre-index promos by channel + date range
    for p in promo_records:
        p["_start"] = datetime.strptime(p["Start_Date"], "%Y-%m-%d").date()
        p["_end"] = datetime.strptime(p["End_Date"], "%Y-%m-%d").date()

    # Channel affinity for SKUs
    def sku_weight_for_outlet(sku: dict, outlet: dict, year: int) -> float:
        w = 1.0
        ch = outlet["Channel"]
        reg = outlet["Region"]
        pg = sku["Pack_Group"]
        cat = sku["Category"]
        pt = sku["Pack_Type"]

        if ch == "HoReCa":
            w *= 3.2 if pg == "Single-Serve" else 0.15
            if pt in ("RGB 250ml", "RGB 330ml", "Can 330ml"):
                w *= 1.7
        elif ch == "Modern Trade":
            w *= 1.6 if pg == "Multi-Serve" else 1.1
            if cat in ("Sparkling Zero", "RTD Tea", "Juice"):
                w *= 1.5
        elif ch == "Wholesale":
            w *= 2.8 if pg == "Multi-Serve" else 0.45
        else:  # Traditional Trade
            w *= 1.5 if pg == "Single-Serve" else 0.95
            if outlet["Has_Company_Cooler"] and pg == "Single-Serve":
                w *= 1.45

        # Regional nuance (Upper Egypt prefers value Multi-Serve & classic; Cairo/Alex lead Zero Sugar & Energy/RTD)
        if reg in ("Greater Cairo", "Alexandria"):
            if cat in ("Sparkling Zero", "Energy", "RTD Tea"):
                w *= 1.65
        elif reg == "Upper Egypt":
            if cat in ("Sparkling Zero", "RTD Tea"):
                w *= 0.35
            if pg == "Multi-Serve":
                w *= 1.35

        # Strategic 2026 YoY shifts: Zero Sugar +28%, Single-Serve +12%, Multi-Serve +3%
        if year == 2026:
            if cat == "Sparkling Zero":
                w *= 1.32
            elif pg == "Single-Serve":
                w *= 1.10

        return max(w, 0.02)

    # Precompute SKU sampling weights per (Region, Channel, Has_Cooler, Year)
    weight_cache: dict[tuple, list[float]] = {}
    for o in outlet_records:
        for yr in (2025, 2026):
            key = (o["Region"], o["Channel"], o["Has_Company_Cooler"], yr)
            if key not in weight_cache:
                weight_cache[key] = [sku_weight_for_outlet(s, o, yr) for s in sku_records]

    # Channel affinity for outlet selection frequency + case volume
    channel_visit_mult = {
        "Traditional Trade": 2.4,
        "Modern Trade": 1.05,
        "HoReCa": 1.45,
        "Wholesale": 0.75,
    }
    outlet_weights = [o["_latent_size"] * channel_visit_mult[o["Channel"]] for o in outlet_records]

    start_dt = date(2025, 1, 1)
    end_dt = date(2026, 12, 15)  # Current local date is Dec 18, 2026! Keep realistic up to Dec 15, 2026
    total_days = (end_dt - start_dt).days + 1

    rows = []
    inv_seq = 100001

    for offset in range(total_days):
        cur_date = start_dt + timedelta(days=offset)
        yr = cur_date.year

        # YoY overall organic order frequency growth +5% in 2026
        base_invoices_today = 24 if yr == 2025 else 26
        # Seasonal invoice volume
        s_day = seasonality_factor(cur_date, "Modern Trade", "Single-Serve", "Sparkling")
        n_invoices = max(12, int(np.random.poisson(base_invoices_today * s_day)))

        # Active promos today
        active_promos_today = [p for p in promo_records if p["_start"] <= cur_date <= p["_end"]]

        chosen_outlets = random.choices(outlet_records, weights=outlet_weights, k=n_invoices)

        for outlet in chosen_outlets:
            # Skip occasional closed outlets (random churn in Tier C)
            onb = datetime.strptime(outlet["Onboarded_Date"], "%Y-%m-%d").date()
            if cur_date < onb:
                continue

            inv_id = f"INV-{yr}-{inv_seq}"
            inv_seq += 1

            ch = outlet["Channel"]
            # Drop size (number of distinct SKUs on invoice)
            if ch == "Modern Trade":
                n_lines = random.choices([2, 3, 4, 5], weights=[0.2, 0.35, 0.3, 0.15], k=1)[0]
            elif ch == "Wholesale":
                n_lines = random.choices([2, 3, 4], weights=[0.35, 0.45, 0.2], k=1)[0]
            elif ch == "HoReCa":
                n_lines = random.choices([2, 3, 4], weights=[0.4, 0.45, 0.15], k=1)[0]
            else:
                n_lines = random.choices([1, 2, 3], weights=[0.35, 0.45, 0.20], k=1)[0]

            w_key = (outlet["Region"], ch, outlet["Has_Company_Cooler"], yr)
            probs = np.array(weight_cache[w_key], dtype=float)
            probs /= probs.sum()
            chosen_idx = np.random.choice(len(sku_records), size=min(n_lines, len(sku_records)), replace=False, p=probs)
            skus_picked = [sku_records[idx] for idx in chosen_idx]

            # 2026 inflation / list price realization (~+5.5% price increase in 2026)
            price_mult = 1.0 if yr == 2025 else 1.055
            cogs_mult = 1.0 if yr == 2025 else 1.045

            for sku in skus_picked:
                # Base physical cases per line calibrated to realistic FMCG channel mix
                base_qty = {
                    "Modern Trade": 12.0,
                    "Wholesale": 22.0,
                    "HoReCa": 6.5,
                    "Traditional Trade": 6.0,
                }[ch] * outlet["_latent_size"] * 0.52

                seas = seasonality_factor(cur_date, ch, sku["Pack_Group"], sku["Category"])

                # Check matching promo
                matched_promo = None
                for p in active_promos_today:
                    if p["Target_Channel"] != ch:
                        continue
                    seg = p["Target_Segment"]
                    if (
                        seg == "All"
                        or (seg == "Multi-Serve" and sku["Pack_Group"] == "Multi-Serve")
                        or (seg == "Single-Serve" and sku["Pack_Group"] == "Single-Serve")
                        or (seg == "Zero Sugar" and sku["Category"] == "Sparkling Zero")
                    ):
                        matched_promo = p
                        break

                uplift = matched_promo["_uplift_mult"] if matched_promo else 1.0
                expected_qty = max(1.0, base_qty * seas * uplift)
                phys_cases = max(1, int(np.random.poisson(expected_qty)))

                # Credit note / Return (~1.3% of lines)
                is_return = random.random() < 0.013
                if is_return:
                    phys_cases = -max(1, min(phys_cases, random.randint(1, 3)))
                    line_type = "Return"
                else:
                    line_type = "Sale"

                # Contractual base discount by channel (On-invoice trade terms)
                base_disc = {
                    "Modern Trade": 0.045,
                    "Wholesale": 0.055,
                    "HoReCa": 0.025,
                    "Traditional Trade": 0.015,
                }[ch]

                promo_disc = matched_promo["Promo_Discount_Pct"] if (matched_promo and not is_return) else 0.0
                # Slight invoice noise in discount
                noise = np.random.uniform(-0.005, 0.005) if not is_return else 0.0
                total_disc_pct = round(max(0.0, min(0.32, base_disc + promo_disc + noise)), 4)

                list_price = round(sku["List_Price_EGP"] * price_mult, 2)
                unit_cogs = round(sku["Unit_COGS_EGP"] * cogs_mult, 2)

                rows.append(
                    {
                        "Invoice_ID": inv_id,
                        "Invoice_Date": cur_date.strftime("%Y-%m-%d"),
                        "Outlet_ID": outlet["Outlet_ID"],
                        "SKU_ID": sku["SKU_ID"],
                        "Sales_Rep_ID": outlet["Sales_Rep_ID"],
                        "Channel": ch,
                        "Region": outlet["Region"],
                        "Line_Type": line_type,
                        "Physical_Cases": phys_cases,
                        "List_Price_EGP": list_price,
                        "Discount_Pct": total_disc_pct,
                        "Unit_COGS_EGP": unit_cogs,
                        "Promo_ID": matched_promo["Promo_ID"] if (matched_promo and not is_return) else None,
                    }
                )

    return pd.DataFrame(rows)


def make_dirty_transactions(df_clean: pd.DataFrame) -> pd.DataFrame:
    df = df_clean.copy()

    # 1. Mixed unambiguous date formats + whitespace
    dates_dt = pd.to_datetime(df["Invoice_Date"])
    idx_iso_space = df.index[::17]
    idx_dmy_mon = df.index[3::19]
    idx_slash = df.index[7::23]

    df.loc[idx_iso_space, "Invoice_Date"] = " " + df.loc[idx_iso_space, "Invoice_Date"] + " "
    df.loc[idx_dmy_mon, "Invoice_Date"] = dates_dt.loc[idx_dmy_mon].dt.strftime("%d-%b-%Y")
    df.loc[idx_slash, "Invoice_Date"] = dates_dt.loc[idx_slash].dt.strftime("%Y/%m/%d")

    # 2. Inconsistent Channel & Region casing / extra spaces
    df.loc[df.index[::13], "Channel"] = df.loc[df.index[::13], "Channel"].str.lower()
    df.loc[df.index[5::29], "Channel"] = "  " + df.loc[df.index[5::29], "Channel"] + " "
    df.loc[df.index[::15], "Region"] = df.loc[df.index[::15], "Region"].str.upper()

    # 3. String nulls in Promo_ID
    df["Promo_ID"] = df["Promo_ID"].astype("object")
    null_mask = df["Promo_ID"].isna()
    null_indices = df[null_mask].index
    df.loc[null_indices[::9], "Promo_ID"] = "N/A"
    df.loc[null_indices[1::11], "Promo_ID"] = "NULL"
    df.loc[null_indices[2::13], "Promo_ID"] = "-"

    # 4. Exact duplicate DMS sync rows (~1.0%)
    dup_sample = df.sample(frac=0.01, random_state=SEED)
    df = pd.concat([df, dup_sample], ignore_index=True)

    # 5. Zero-quantity / orphan test lines to be cleaned out by Power Query
    bad_rows = pd.DataFrame(
        [
            {
                "Invoice_ID": "INV-TEST-001",
                "Invoice_Date": "2025-06-15",
                "Outlet_ID": "TEST-001",
                "SKU_ID": "SKU-101",
                "Sales_Rep_ID": "REP-TEST",
                "Channel": "Modern Trade",
                "Region": "Greater Cairo",
                "Line_Type": "Sale",
                "Physical_Cases": 0,
                "List_Price_EGP": 295.0,
                "Discount_Pct": 0.0,
                "Unit_COGS_EGP": 158.0,
                "Promo_ID": None,
            },
            {
                "Invoice_ID": "INV-TEST-002",
                "Invoice_Date": "2026-03-10",
                "Outlet_ID": "TEST-001",
                "SKU_ID": "SKU-105",
                "Sales_Rep_ID": "REP-TEST",
                "Channel": "Modern Trade",
                "Region": "Greater Cairo",
                "Line_Type": "Sale",
                "Physical_Cases": 10,
                "List_Price_EGP": 285.0,
                "Discount_Pct": 0.05,
                "Unit_COGS_EGP": 186.0,
                "Promo_ID": None,
            },
        ]
    )
    df = pd.concat([df, bad_rows], ignore_index=True)
    # Shuffle slightly at chunk boundaries while mostly chronological
    return df.sample(frac=1.0, random_state=SEED).reset_index(drop=True)


def build_wide_targets(df_sales: pd.DataFrame, df_skus: pd.DataFrame) -> pd.DataFrame:
    """
    Create realistic monthly NSR targets in WIDE format (Jan..Dec columns)
    so Power Query demonstrates Table.UnpivotOtherColumns!
    """
    merged = df_sales.merge(df_skus[["SKU_ID", "UC_Factor"]], on="SKU_ID", how="left")
    merged["dt"] = pd.to_datetime(merged["Invoice_Date"])
    merged["Year"] = merged["dt"].dt.year
    merged["Month"] = merged["dt"].dt.month
    merged["NSR"] = merged["Physical_Cases"] * merged["List_Price_EGP"] * (1.0 - merged["Discount_Pct"])

    grouped = (
        merged.groupby(["Year", "Region", "Channel", "Month"], as_index=False)["NSR"]
        .sum()
    )
    # Target is realistic budget: actual +/- slight regional variance (stretch target ~ +3% on average)
    rng = np.random.default_rng(SEED)
    grouped["Target_NSR_EGP"] = (grouped["NSR"] * rng.uniform(0.96, 1.09, size=len(grouped))).round(-2)

    month_names = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
    }
    grouped["Month_Name"] = grouped["Month"].map(month_names)
    wide = grouped.pivot(index=["Year", "Region", "Channel"], columns="Month_Name", values="Target_NSR_EGP").reset_index()
    ordered_cols = ["Year", "Region", "Channel"] + [month_names[m] for m in range(1, 13)]
    wide = wide[ordered_cols].fillna(0.0)
    return wide


def main() -> None:
    print("Building master SKUs...")
    skus_clean = build_skus()
    skus_dirty = make_dirty_skus(skus_clean)
    skus_dirty.to_csv(RAW_DIR / "master_skus.csv", index=False)

    print("Building master outlets...")
    outlets_clean = build_outlets()
    outlets_dirty = make_dirty_outlets(outlets_clean)
    outlets_dirty.to_csv(RAW_DIR / "master_outlets.csv", index=False)

    print("Building promo calendar...")
    promos_clean = build_promotions()
    promos_dirty = make_dirty_promotions(promos_clean)
    promos_dirty.to_csv(RAW_DIR / "promo_calendar.csv", index=False)

    print("Generating 2025-2026 DMS invoice lines...")
    tx_clean = generate_transactions(skus_clean, outlets_clean, promos_clean)
    tx_dirty = make_dirty_transactions(tx_clean)
    tx_dirty.to_csv(RAW_DIR / "dms_invoices_2025_2026.csv", index=False)

    print("Building wide monthly targets table...")
    targets_wide = build_wide_targets(tx_clean, skus_clean)
    targets_wide.to_csv(RAW_DIR / "sales_targets_monthly.csv", index=False)

    print(f"Done! Raw files created in {RAW_DIR}")
    print(f"  - master_skus.csv: {len(skus_dirty):,} rows")
    print(f"  - master_outlets.csv: {len(outlets_dirty):,} rows")
    print(f"  - promo_calendar.csv: {len(promos_dirty):,} rows")
    print(f"  - dms_invoices_2025_2026.csv: {len(tx_dirty):,} rows")
    print(f"  - sales_targets_monthly.csv: {len(targets_wide):,} rows (wide)")


if __name__ == "__main__":
    main()
