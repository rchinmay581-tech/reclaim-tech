import json
import urllib.request
from datetime import datetime

import pandas as pd


# ============================================================
# RECLAIM TECH - CORE ENGINE
# ============================================================

FALLBACK_MARKET_PRICES_INR = {
    "Gold (Au)": 12507.00,
    "Platinum (Pt)": 4520.00,
    "Palladium (Pd)": 4180.00,
    "Silver (Ag)": 158.00,
    "Tin (Sn)": 3.45,
    "Cobalt (Co)": 2.95,
    "Nickel (Ni)": 1.72,
    "Copper (Cu)": 0.96,
    "Lithium (Li)": 1.38,
    "Aluminum (Al)": 0.27,
}

METAL_COLUMNS = list(FALLBACK_MARKET_PRICES_INR.keys())

REQUIRED_CATALOG_COLUMNS = [
    "Device_Type", "Brand", "Series", "Model", "Unit_Weight_g"
]


# ============================================================
# LIVE MARKET PRICE FUNCTIONS
# ============================================================

def _fetch_json(url, timeout=8):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _get_yahoo_spot(symbol):
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{symbol}?interval=1d&range=2d"
    )

    try:
        data = _fetch_json(url)
        results = data.get("chart", {}).get("result") or []

        if not results:
            return None

        meta = results[0].get("meta", {})
        price = meta.get("regularMarketPrice") or meta.get("previousClose")

        if price is not None and float(price) > 0:
            return float(price)

    except Exception:
        return None

    return None


def _get_live_usd_inr():
    urls = [
        "https://open.er-api.com/v6/latest/USD",
        "https://api.frankfurter.app/latest?from=USD&to=INR",
    ]

    for url in urls:
        try:
            data = _fetch_json(url)

            rates = data.get("rates", {})
            inr = rates.get("INR")

            if inr and float(inr) > 0:
                return float(inr)

        except Exception:
            continue

    return _get_yahoo_spot("USDINR=X")


def fetch_live_commodity_prices(current_rates=None):
    """
    Returns:
        updated_rates, is_live, status_message

    Existing/fallback prices are preserved when live services fail.
    """

    updated = dict(
        current_rates
        if current_rates
        else FALLBACK_MARKET_PRICES_INR
    )

    usd_inr = _get_live_usd_inr()

    if not usd_inr:
        return (
            updated,
            False,
            "Live exchange-rate service unavailable. Stored rates preserved.",
        )

    troy_ounce_to_g = 31.1034768
    pound_to_g = 453.59237
    metric_tonne_to_g = 1_000_000.0

    tickers = {
        "Gold (Au)": ("GC=F", troy_ounce_to_g, 1.092),
        "Silver (Ag)": ("SI=F", troy_ounce_to_g, 1.092),
        "Platinum (Pt)": ("PL=F", troy_ounce_to_g, 1.092),
        "Palladium (Pd)": ("PA=F", troy_ounce_to_g, 1.092),
        "Copper (Cu)": ("HG=F", pound_to_g, 1.05),
        "Aluminum (Al)": ("ALI=F", metric_tonne_to_g, 1.05),
    }

    live_count = 0

    for metal, (symbol, divisor, parity) in tickers.items():
        spot = _get_yahoo_spot(symbol)

        if spot is not None and spot > 0:
            updated[metal] = round(
                (spot * usd_inr / divisor) * parity,
                2,
            )
            live_count += 1

    timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p")

    if live_count:
        status = (
            f"Live market data updated for {live_count} metals. "
            f"USD/INR: ₹{usd_inr:.2f}. Updated: {timestamp}"
        )
        return updated, True, status

    return (
        updated,
        False,
        f"Exchange rate obtained (₹{usd_inr:.2f}), but commodity "
        f"prices were unavailable. Existing rates preserved. {timestamp}",
    )


# ============================================================
# MATERIAL RECOVERY PROFILES
# Approximate grams of each metal per kilogram of device
# ============================================================

CUSTOM_PROFILES = {
    "Flagship Smartphone / High-Grade PCB": {
        "Gold (Au)": 0.36,
        "Platinum (Pt)": 0.02,
        "Palladium (Pd)": 0.15,
        "Silver (Ag)": 3.60,
        "Tin (Sn)": 12.0,
        "Cobalt (Co)": 28.5,
        "Nickel (Ni)": 8.8,
        "Copper (Cu)": 135.0,
        "Lithium (Li)": 4.5,
        "Aluminum (Al)": 115.0,
    },
    "Mid-Range Smartphone / Tablet": {
        "Gold (Au)": 0.28,
        "Platinum (Pt)": 0.01,
        "Palladium (Pd)": 0.11,
        "Silver (Ag)": 3.05,
        "Tin (Sn)": 10.6,
        "Cobalt (Co)": 27.0,
        "Nickel (Ni)": 8.3,
        "Copper (Cu)": 120.0,
        "Lithium (Li)": 4.2,
        "Aluminum (Al)": 95.0,
    },
    "Laptop / Ultrabook Assembly": {
        "Gold (Au)": 0.25,
        "Platinum (Pt)": 0.01,
        "Palladium (Pd)": 0.09,
        "Silver (Ag)": 1.20,
        "Tin (Sn)": 9.8,
        "Cobalt (Co)": 29.5,
        "Nickel (Ni)": 9.6,
        "Copper (Cu)": 168.0,
        "Lithium (Li)": 4.7,
        "Aluminum (Al)": 375.0,
    },
    "Desktop Motherboard / Server Board": {
        "Gold (Au)": 0.34,
        "Platinum (Pt)": 0.015,
        "Palladium (Pd)": 0.14,
        "Silver (Ag)": 1.90,
        "Tin (Sn)": 18.5,
        "Cobalt (Co)": 0.2,
        "Nickel (Ni)": 15.0,
        "Copper (Cu)": 240.0,
        "Lithium (Li)": 0.1,
        "Aluminum (Al)": 180.0,
    },
    "Gold-Pin CPU / High-Density IC": {
        "Gold (Au)": 1.52,
        "Platinum (Pt)": 0.04,
        "Palladium (Pd)": 0.31,
        "Silver (Ag)": 3.05,
        "Tin (Sn)": 17.8,
        "Cobalt (Co)": 0.0,
        "Nickel (Ni)": 24.5,
        "Copper (Cu)": 238.0,
        "Lithium (Li)": 0.0,
        "Aluminum (Al)": 20.0,
    },
    "Graphics Card (GPU) / Gaming Console": {
        "Gold (Au)": 0.45,
        "Platinum (Pt)": 0.02,
        "Palladium (Pd)": 0.16,
        "Silver (Ag)": 2.10,
        "Tin (Sn)": 16.5,
        "Cobalt (Co)": 0.0,
        "Nickel (Ni)": 18.0,
        "Copper (Cu)": 285.0,
        "Lithium (Li)": 0.0,
        "Aluminum (Al)": 290.0,
    },
}


# ============================================================
# ENVIRONMENTAL ESTIMATES
# Approximate kg CO2 saved per gram recovered
# ============================================================

CO2_SAVED_PER_G = {
    "Gold (Au)": 16.5,
    "Platinum (Pt)": 22.0,
    "Palladium (Pd)": 18.5,
    "Silver (Ag)": 0.42,
    "Tin (Sn)": 0.018,
    "Cobalt (Co)": 0.035,
    "Nickel (Ni)": 0.014,
    "Copper (Cu)": 0.004,
    "Lithium (Li)": 0.015,
    "Aluminum (Al)": 0.011,
}


# ============================================================
# HARDWARE DAMAGE PROFILES
# ============================================================

HARDWARE_DAMAGES = {
    "Cracked / Shattered Display": {
        "resale_mult": 0.56,
        "eff_delta": 0,
        "repair_inr": 3800.0,
        "note": "Display assembly replacement may be required.",
    },
    "Dead / Non-Booting Motherboard": {
        "resale_mult": 0.14,
        "eff_delta": -2,
        "repair_inr": 5800.0,
        "note": "Device may be suitable for component recovery.",
    },
    "Swollen / Degraded Lithium Battery": {
        "resale_mult": 0.78,
        "eff_delta": -3,
        "repair_inr": 1900.0,
        "note": "Battery requires safe isolation and specialist handling.",
    },
    "Water / Liquid Corrosion Damage": {
        "resale_mult": 0.20,
        "eff_delta": -6,
        "repair_inr": 4800.0,
        "note": "Corrosion may reduce recovery and resale potential.",
    },
    "Broken Charging Port / USB-C": {
        "resale_mult": 0.85,
        "eff_delta": 0,
        "repair_inr": 950.0,
        "note": "Charging port replacement may restore usability.",
    },
    "Cracked Back Glass / Bent Chassis": {
        "resale_mult": 0.74,
        "eff_delta": -1,
        "repair_inr": 2200.0,
        "note": "Cosmetic or frame damage may reduce resale value.",
    },
    "Faulty Camera Module / FaceID": {
        "resale_mult": 0.72,
        "eff_delta": 0,
        "repair_inr": 2900.0,
        "note": "Camera or sensor replacement may be required.",
    },
    "No Network / Wi-Fi / Baseband IC Fault": {
        "resale_mult": 0.45,
        "eff_delta": -1,
        "repair_inr": 3400.0,
        "note": "Connectivity or board-level repair may be required.",
    },
    "Overheating / Thermal Throttling / Fan Failure": {
        "resale_mult": 0.80,
        "eff_delta": 0,
        "repair_inr": 1300.0,
        "note": "Cooling system service may improve performance.",
    },
    "Dead Pixels / OLED Green Line": {
        "resale_mult": 0.54,
        "eff_delta": 0,
        "repair_inr": 4600.0,
        "note": "Display panel replacement may be required.",
    },
    "Faulty Speaker / Mic / Audio IC": {
        "resale_mult": 0.88,
        "eff_delta": 0,
        "repair_inr": 900.0,
        "note": "Audio component repair may restore functionality.",
    },
    "Corrupted Storage / NAND Failure": {
        "resale_mult": 0.22,
        "eff_delta": -2,
        "repair_inr": 4200.0,
        "note": "Storage or board-level repair may be required.",
    },
    "Missing Battery / Stripped Screws": {
        "resale_mult": 0.65,
        "eff_delta": -5,
        "repair_inr": 1500.0,
        "note": "Missing battery reduces battery-material recovery.",
    },
    "BIOS / Activation / FRP Locked": {
        "resale_mult": 0.18,
        "eff_delta": 0,
        "repair_inr": 0.0,
        "note": "Resolve ownership and access locks before resale.",
    },
}# ============================================================
# RECYCLER DIRECTORY
# ============================================================

AUTHORIZED_RECYCLERS = [
    {
        "Center Name": "E-Parisaraa Pvt. Ltd. (Dabaspet)",
        "City": "Bengaluru",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "PCB Refining, Precious Metals, IT Asset Disposal",
        "lat": 13.2257,
        "lon": 77.2410,
    },
    {
        "Center Name": "Saahas Zero Waste E-Waste Hub",
        "City": "Bengaluru",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "Corporate and Household E-Waste Collection, EPR",
        "lat": 12.9141,
        "lon": 77.6411,
    },
    {
        "Center Name": "Cerebra Integrated Technologies",
        "City": "Bengaluru",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "Large-Scale Dismantling and Refining",
        "lat": 13.0285,
        "lon": 77.5197,
    },
    {
        "Center Name": "Zolopik E-Waste Recycling",
        "City": "Bengaluru",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "Doorstep Pickup, Data Destruction, EPR",
        "lat": 12.9716,
        "lon": 77.5946,
    },
    {
        "Center Name": "Ash Recyclers (Peenya Industrial)",
        "City": "Bengaluru",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "Industrial and Telecom E-Waste Dismantling",
        "lat": 13.0329,
        "lon": 77.5273,
    },
    {
        "Center Name": "Mysuru Eco E-Waste Collection",
        "City": "Mysuru",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "Consumer Electronics and Battery Drop-off",
        "lat": 12.2958,
        "lon": 76.6394,
    },
    {
        "Center Name": "Mangaluru Coastal E-Waste Center",
        "City": "Mangaluru",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "IT Hardware and Marine Electronics Recycling",
        "lat": 12.9141,
        "lon": 74.8560,
    },
    {
        "Center Name": "Hubballi-Dharwad Green Recyclers",
        "City": "Hubballi",
        "State": "Karnataka",
        "Auth": "Listed in project data - verify current status",
        "Services": "North Karnataka E-Waste Aggregation",
        "lat": 15.3647,
        "lon": 75.1240,
    },
    {
        "Center Name": "Attero Recycling Pvt. Ltd.",
        "City": "Roorkee / Noida",
        "State": "Uttarakhand / Uttar Pradesh",
        "Auth": "Listed in project data - verify current status",
        "Services": "Hydrometallurgical Material Recovery",
        "lat": 28.5355,
        "lon": 77.3910,
    },
    {
        "Center Name": "Eco Recycling Ltd. (Ecoreco)",
        "City": "Mumbai",
        "State": "Maharashtra",
        "Auth": "Listed in project data - verify current status",
        "Services": "EPR Compliance and Material Recovery",
        "lat": 19.1136,
        "lon": 72.8697,
    },
    {
        "Center Name": "TES-AMM India Pvt. Ltd.",
        "City": "Chennai",
        "State": "Tamil Nadu",
        "Auth": "Listed in project data - verify current status",
        "Services": "IT Asset Management and Recycling",
        "lat": 12.9719,
        "lon": 80.0436,
    },
    {
        "Center Name": "Ramky Enviro E-Waste Facility",
        "City": "Hyderabad",
        "State": "Telangana",
        "Auth": "Listed in project data - verify current status",
        "Services": "Hazardous and E-Waste Processing",
        "lat": 17.3850,
        "lon": 78.4867,
    },
]


# ============================================================
# SAMPLE CATALOGUE FALLBACK
# ============================================================

def get_initial_catalog():
    sample = {
        "Smartphones": {
            "Apple": {
                "iPhone Series": {
                    "iPhone 16 Pro Max": {
                        "unit_weight_g": 227.0,
                        "yields_g_per_kg": CUSTOM_PROFILES[
                            "Flagship Smartphone / High-Grade PCB"
                        ],
                    }
                }
            },
            "Samsung": {
                "Galaxy S Series": {
                    "Galaxy S25 Ultra": {
                        "unit_weight_g": 218.0,
                        "yields_g_per_kg": CUSTOM_PROFILES[
                            "Flagship Smartphone / High-Grade PCB"
                        ],
                    }
                }
            },
        },
        "Laptops": {
            "Apple": {
                "MacBook Pro": {
                    "MacBook Pro 16 M4 Max": {
                        "unit_weight_g": 2150.0,
                        "yields_g_per_kg": CUSTOM_PROFILES[
                            "Laptop / Ultrabook Assembly"
                        ],
                    }
                }
            }
        },
    }

    flat = [
        {
            "dt": "Smartphones",
            "br": "Apple",
            "sr": "iPhone Series",
            "md": "iPhone 16 Pro Max",
            "label": "Apple iPhone 16 Pro Max (Smartphones)",
        },
        {
            "dt": "Smartphones",
            "br": "Samsung",
            "sr": "Galaxy S Series",
            "md": "Galaxy S25 Ultra",
            "label": "Samsung Galaxy S25 Ultra (Smartphones)",
        },
        {
            "dt": "Laptops",
            "br": "Apple",
            "sr": "MacBook Pro",
            "md": "MacBook Pro 16 M4 Max",
            "label": "Apple MacBook Pro 16 M4 Max (Laptops)",
        },
    ]

    return sample, flat, len(flat)


# ============================================================
# CSV CATALOGUE LOADER
# ============================================================

def load_catalog_from_csv(file_obj):
    df = pd.read_csv(file_obj)

    missing = [
        column
        for column in REQUIRED_CATALOG_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            "Catalogue is missing required columns: "
            + ", ".join(missing)
        )

    for column in REQUIRED_CATALOG_COLUMNS:
        df[column] = df[column].fillna("").astype(str).str.strip()

    df["Unit_Weight_g"] = pd.to_numeric(
        df["Unit_Weight_g"],
        errors="coerce",
    )

    df = df[
        (df["Model"] != "")
        & (df["Brand"] != "")
        & (df["Unit_Weight_g"] > 0)
    ].copy()

    for metal in METAL_COLUMNS:
        if metal not in df.columns:
            df[metal] = 0.0

        df[metal] = pd.to_numeric(
            df[metal],
            errors="coerce",
        ).fillna(0.0).clip(lower=0.0)

    cat_dict = {}
    flat_list = []

    for _, row in df.iterrows():
        device_type = row["Device_Type"] or "Other"
        brand = row["Brand"] or "Unknown"
        series = row["Series"] or "Other"
        model = row["Model"]

        yields = {
            metal: float(row[metal])
            for metal in METAL_COLUMNS
        }

        model_info = {
            "unit_weight_g": float(row["Unit_Weight_g"]),
            "yields_g_per_kg": yields,
        }

        cat_dict.setdefault(
            device_type, {}
        ).setdefault(
            brand, {}
        ).setdefault(
            series, {}
        )[model] = model_info

        flat_list.append({
            "dt": device_type,
            "br": brand,
            "sr": series,
            "md": model,
            "label": f"{brand} {model} ({device_type} - {series})",
        })

    return cat_dict, flat_list, len(flat_list)


# ============================================================
# DAMAGE ADJUSTMENTS
# ============================================================

def apply_damage_adjustments(model_info, selected_damages, base_efficiency):
    if not isinstance(model_info, dict):
        raise ValueError("Invalid device model information.")

    unit_weight = float(model_info.get("unit_weight_g", 0))

    if unit_weight <= 0:
        raise ValueError("Device weight must be greater than zero.")

    adjusted_yields = dict(
        model_info.get("yields_g_per_kg", {})
    )

    adjusted_info = {
        "unit_weight_g": unit_weight,
        "yields_g_per_kg": adjusted_yields,
    }

    resale_multiplier = 1.0
    efficiency = float(base_efficiency)
    notes = []

    for damage in selected_damages or []:
        info = HARDWARE_DAMAGES.get(damage)

        if not info:
            continue

        resale_multiplier *= float(info["resale_mult"])
        efficiency += float(info["eff_delta"])

        notes.append(
            f"{damage}: {info['note']} "
            f"(Estimated repair: ₹{info['repair_inr']:,.0f})"
        )

        if damage == "Missing Battery / Stripped Screws":
            adjusted_yields["Cobalt (Co)"] = (
                adjusted_yields.get("Cobalt (Co)", 0) * 0.15
            )
            adjusted_yields["Lithium (Li)"] = (
                adjusted_yields.get("Lithium (Li)", 0) * 0.15
            )

    efficiency = max(40.0, min(100.0, efficiency))
    resale_multiplier = max(0.08, resale_multiplier)

    return adjusted_info, resale_multiplier, efficiency, notes


# ============================================================
# SAFETY ALERTS
# ============================================================

def get_safety_alerts(yields_g_per_kg):
    alerts = []

    lithium = float(yields_g_per_kg.get("Lithium (Li)", 0))
    cobalt = float(yields_g_per_kg.get("Cobalt (Co)", 0))
    gold = float(yields_g_per_kg.get("Gold (Au)", 0))

    if lithium > 0.5 or cobalt > 2.0:
        alerts.append(
            "Lithium-ion battery safety: isolate batteries and use "
            "appropriate specialist handling before processing."
        )

    if gold >= 0.35:
        alerts.append(
            "High-grade PCB profile: precious-metal recovery may be "
            "possible through an appropriately equipped recycler."
        )

    return alerts# ============================================================
# RECOVERY CALCULATION
# ============================================================

def calculate_recovery(
    model_info,
    mode,
    batch_kg,
    unit_count,
    efficiency,
    proc_cost_kg,
    epr_rate_kg,
    active_prices,
):
    unit_weight = float(model_info.get("unit_weight_g", 0))

    if unit_weight <= 0:
        raise ValueError("Device unit weight must be greater than zero.")

    if mode == "units":
        units = int(unit_count)

        if units < 1:
            raise ValueError("Device quantity must be at least 1.")

        total_kg = (units * unit_weight) / 1000.0

    elif mode == "weight":
        total_kg = float(batch_kg)

        if total_kg <= 0:
            raise ValueError("Batch weight must be greater than zero.")

        units = max(
            1,
            int(round((total_kg * 1000.0) / unit_weight)),
        )

    else:
        raise ValueError("Mode must be 'units' or 'weight'.")

    efficiency = max(0.0, min(100.0, float(efficiency)))
    efficiency_factor = efficiency / 100.0

    processing_cost_per_kg = max(0.0, float(proc_cost_kg))
    epr_rate_per_kg = max(0.0, float(epr_rate_kg))

    rows = []
    total_gross = 0.0
    total_co2 = 0.0

    yields = model_info.get("yields_g_per_kg", {})

    for metal in METAL_COLUMNS:
        grams_per_kg = max(0.0, float(yields.get(metal, 0.0)))
        rate = max(0.0, float(active_prices.get(metal, 0.0)))

        recovered_grams = (
            total_kg * grams_per_kg * efficiency_factor
        )

        value = recovered_grams * rate
        co2_saved = (
            recovered_grams * CO2_SAVED_PER_G.get(metal, 0.01)
        )

        total_gross += value
        total_co2 += co2_saved

        rows.append({
            "Element": metal,
            "Yield (g/kg)": round(grams_per_kg, 4),
            "Recovered (g)": round(recovered_grams, 4),
            "Spot Rate (₹/g)": round(rate, 2),
            "Est. Value (₹)": round(value, 2),
        })

    processing_cost = total_kg * processing_cost_per_kg
    epr_revenue = total_kg * epr_rate_per_kg

    net_profit = (
        total_gross + epr_revenue - processing_cost
    )

    summary = {
        "est_units": units,
        "unit_weight_g": unit_weight,
        "batch_kg": round(total_kg, 4),
        "total_gross": round(total_gross, 2),
        "proc_cost": round(processing_cost, 2),
        "epr_revenue": round(epr_revenue, 2),
        "net_profit": round(net_profit, 2),
        "co2_saved_kg": round(total_co2, 2),
    }

    return pd.DataFrame(rows), summary


# ============================================================
# RESALE PLATFORM ESTIMATES
# These are model estimates, not live platform quotations.
# ============================================================

RESALE_PLATFORMS = [
    {"name": "Cashify India", "region": "India", "url": "https://cashify.in", "mult": 1.18, "trend": [0.94, 0.96, 0.98, 1.00, 1.02]},
    {"name": "OLX India", "region": "India", "url": "https://olx.in", "mult": 1.24, "trend": [0.92, 0.95, 0.99, 1.01, 1.04]},
    {"name": "Amazon Renewed IN", "region": "India", "url": "https://amazon.in", "mult": 1.14, "trend": [0.96, 0.97, 0.99, 1.00, 1.01]},
    {"name": "Flipkart Reset", "region": "India", "url": "https://flipkart.com", "mult": 1.12, "trend": [0.95, 0.96, 0.98, 0.99, 1.01]},
    {"name": "ReFit Global", "region": "India", "url": "https://refitglobal.com", "mult": 1.09, "trend": [0.96, 0.98, 0.98, 1.00, 1.01]},
    {"name": "Budli.in", "region": "India", "url": "https://budli.in", "mult": 1.05, "trend": [0.97, 0.98, 0.99, 1.00, 1.00]},
    {"name": "Sahivalue", "region": "India", "url": "https://sahivalue.com", "mult": 1.07, "trend": [0.95, 0.97, 0.98, 1.00, 1.01]},
    {"name": "Yaantra", "region": "India", "url": "https://yaantra.com", "mult": 1.03, "trend": [0.98, 0.98, 0.99, 1.00, 1.00]},
    {"name": "Recycledevice", "region": "India", "url": "https://recycledevice.com", "mult": 1.01, "trend": [0.99, 0.99, 1.00, 1.00, 1.00]},
    {"name": "InstaCash", "region": "India", "url": "https://getinstacash.in", "mult": 1.06, "trend": [0.96, 0.97, 0.99, 1.00, 1.01]},
    {"name": "ControlZ", "region": "India", "url": "https://controlz.world", "mult": 1.15, "trend": [0.94, 0.96, 0.99, 1.01, 1.02]},
    {"name": "QuikrBazaar", "region": "India", "url": "https://quikr.com", "mult": 0.96, "trend": [1.02, 1.01, 1.00, 0.99, 0.98]},
    {"name": "Croma Exchange", "region": "India", "url": "https://croma.com", "mult": 0.92, "trend": [1.02, 1.01, 1.00, 0.98, 0.97]},
    {"name": "eBay Global", "region": "Global", "url": "https://ebay.com", "mult": 1.28, "trend": [0.91, 0.95, 0.98, 1.02, 1.05]},
    {"name": "Swappa", "region": "Global", "url": "https://swappa.com", "mult": 1.26, "trend": [0.93, 0.96, 0.99, 1.01, 1.04]},
    {"name": "Back Market", "region": "Global", "url": "https://backmarket.com", "mult": 1.21, "trend": [0.94, 0.97, 0.99, 1.01, 1.03]},
    {"name": "Gazelle", "region": "Global", "url": "https://gazelle.com", "mult": 1.02, "trend": [0.98, 0.99, 1.00, 1.00, 1.00]},
    {"name": "Decluttr", "region": "Global", "url": "https://decluttr.com", "mult": 0.98, "trend": [1.01, 1.00, 1.00, 0.99, 0.99]},
    {"name": "SellCell", "region": "Global", "url": "https://sellcell.com", "mult": 1.19, "trend": [0.95, 0.97, 0.99, 1.01, 1.02]},
    {"name": "itsWorthMore", "region": "Global", "url": "https://itsworthmore.com", "mult": 1.16, "trend": [0.95, 0.97, 0.98, 1.00, 1.02]},
    {"name": "BuyBackWorld", "region": "Global", "url": "https://buybackworld.com", "mult": 1.04, "trend": [0.98, 0.99, 0.99, 1.00, 1.00]},
    {"name": "Reboxed UK", "region": "Global", "url": "https://reboxed.co", "mult": 1.13, "trend": [0.96, 0.97, 0.99, 1.00, 1.01]},
    {"name": "MusicMagpie", "region": "Global", "url": "https://musicmagpie.co.uk", "mult": 0.95, "trend": [1.02, 1.01, 1.00, 0.99, 0.98]},
    {"name": "Apple Trade-In", "region": "Global", "url": "https://apple.com", "mult": 0.89, "trend": [1.03, 1.02, 1.00, 0.98, 0.96]},
    {"name": "Samsung Trade-In", "region": "Global", "url": "https://samsung.com", "mult": 0.91, "trend": [1.02, 1.01, 1.00, 0.99, 0.97]},
]


def _estimate_base_unit_resale(
    device_type,
    brand,
    model_name,
    scrap_net_per_unit,
):
    device_type = str(device_type).strip()
    brand = str(brand).lower().strip()
    model = str(model_name).lower().strip()
    combined = f"{brand} {model}"

    base_values = {
        "Smartphones": 11000.0,
        "Laptops": 24000.0,
        "Tablets": 13500.0,
        "Wearables": 6000.0,
        "Gaming Consoles": 17500.0,
    }

    base = base_values.get(device_type, 9000.0)

    if device_type == "Smartphones":
        if any(term in combined for term in [
            "pro max", "ultra", "z fold", "iphone 16 pro",
            "iphone 17", "s25", "s26", "find x8", "find x9",
            "x200", "x300", "magic 7", "magic 8",
        ]):
            base = 46000.0
        elif any(term in combined for term in [
            "iphone 14", "iphone 15", "iphone 16", "s23", "s24",
            "pixel 8", "pixel 9", "oneplus 12", "oneplus 13",
            "xiaomi 14", "xiaomi 15",
        ]):
            base = 28500.0
        elif any(term in combined for term in [
            "reno", "vivo v", "nord", "a54", "a55", "a56",
            "s21 fe", "s23 fe", "iqoo neo", "nothing phone",
            "edge 50", "edge 60", "narzo", "poco m", "redmi",
            "galaxy a", "galaxy m", "moto g", "itel",
        ]):
            base = 4400.0

    elif device_type == "Laptops":
        if any(term in combined for term in [
            "m4 max", "m3 max", "m2 max", "alienware",
            "rog strix", "zephyrus", "legion 7", "razer blade",
        ]):
            base = 65000.0
        elif any(term in combined for term in [
            "macbook pro", "macbook air", "xps", "x1 carbon",
            "yoga 9", "zenbook",
        ]):
            base = 39000.0
        elif any(term in combined for term in [
            "chromebook", "ideapad 1", "aspire 3", "hp 14s",
        ]):
            base = 9500.0

    elif device_type == "Tablets":
        if any(term in combined for term in [
            "ipad pro", "ipad air", "s9 ultra", "s10 ultra",
        ]):
            base = 42000.0
        elif any(term in combined for term in [
            "kindle", "fire hd", "tab a7", "tab a8", "tab a9",
        ]):
            base = 4800.0

    elif device_type == "Wearables":
        if any(term in combined for term in [
            "ultra", "fenix", "epix", "marq", "oura",
        ]):
            base = 26000.0
        elif any(term in combined for term in [
            "band", "bip", "noise", "boat", "redmi watch",
        ]):
            base = 1150.0

    elif device_type == "Gaming Consoles":
        if any(term in combined for term in [
            "ps5 pro", "rog ally x", "switch 2",
        ]):
            base = 33000.0
        elif any(term in combined for term in [
            "ps5", "series x", "switch oled", "steam deck",
        ]):
            base = 22500.0

    return max(base, float(scrap_net_per_unit) * 1.15)


def evaluate_resell_platforms(
    device_type,
    scrap_net_profit,
    est_units,
    effective_condition,
    brand="",
    model_name="",
    region_filter="All",
):
    units = max(1, int(est_units))
    scrap_per_unit = max(0.0, float(scrap_net_profit) / units)

    condition = max(0.0, min(1.0, float(effective_condition)))

    anchor = _estimate_base_unit_resale(
        device_type,
        brand,
        model_name,
        scrap_per_unit,
    )

    rows = []

    for platform in RESALE_PLATFORMS:
        if region_filter == "India Only" and platform["region"] != "India":
            continue

        if region_filter == "Global Only" and platform["region"] != "Global":
            continue

        unit_payout = max(
            scrap_per_unit * 0.95,
            anchor * condition * platform["mult"],
        )

        batch_payout = unit_payout * units
        history = [
            round(unit_payout * factor, 2)
            for factor in platform["trend"]
        ]

        if platform["mult"] >= 1.12 and condition >= 0.45:
            level = "High Payout (Tier 1)"
            color = "#16A34A"
            arrow = "▲ High"
        elif platform["mult"] >= 1.00 and condition >= 0.30:
            level = "Moderate Buyback (Tier 2)"
            color = "#D97706"
            arrow = "▶ Average"
        else:
            level = "Low Trade-In (Tier 3)"
            color = "#DC2626"
            arrow = "▼ Low"

        rows.append({
            "Reselling Website": platform["name"],
            "Region": platform["region"],
            "Website Link": platform["url"],
            "Est. Unit Payout (₹)": round(unit_payout, 2),
            "Total Batch Resale (₹)": round(batch_payout, 2),
            "Price Level Indicator": level,
            "Color": color,
            "Arrow": arrow,
            "History": history,
        })

    result = pd.DataFrame(rows)

    if not result.empty:
        result = result.sort_values(
            "Total Batch Resale (₹)",
            ascending=False,
        ).reset_index(drop=True)

    return result


# ============================================================
# REPAIR / RESELL / RECYCLE SIMULATOR
# ============================================================

def simulate_repair_resell_recycle(
    selected_damages,
    est_units,
    scrap_net_profit,
    as_is_resale_total,
    restored_resale_total,
):
    units = max(1, int(est_units))

    raw_repair_cost_per_unit = sum(
        HARDWARE_DAMAGES.get(damage, {}).get("repair_inr", 0.0)
        for damage in (selected_damages or [])
    )

    restored_unit_value = float(restored_resale_total) / units

    if restored_unit_value < 7500:
        repair_scale = 0.38
    elif restored_unit_value < 18000:
        repair_scale = 0.65
    elif restored_unit_value > 45000:
        repair_scale = 1.65
    else:
        repair_scale = 1.0

    total_repair_cost = (
        raw_repair_cost_per_unit * repair_scale * units
    )

    as_is_net = float(as_is_resale_total)
    repaired_gross = float(restored_resale_total)
    recycle_net = float(scrap_net_profit)

    repaired_net = (
        repaired_gross - total_repair_cost
        if selected_damages
        else as_is_net
    )

    pathways = [
        {
            "Strategy": "1. Resell As-Is (Direct)",
            "Gross Revenue (₹)": round(as_is_net, 2),
            "Repair / Refining Cost (₹)": 0.0,
            "Net Profit (₹)": round(as_is_net, 2),
        },
        {
            "Strategy": "2. Repair & Resell (Refurbish)",
            "Gross Revenue (₹)": round(repaired_gross, 2),
            "Repair / Refining Cost (₹)": round(total_repair_cost, 2),
            "Net Profit (₹)": round(repaired_net, 2),
        },
        {
            "Strategy": "3. Urban Mining (Scrap + EPR)",
            "Gross Revenue (₹)": round(recycle_net, 2),
            "Repair / Refining Cost (₹)": 0.0,
            "Net Profit (₹)": round(recycle_net, 2),
        },
    ]

    result = pd.DataFrame(pathways)
    best = result.loc[result["Net Profit (₹)"].idxmax()]

    return (
        result,
        str(best["Strategy"]),
        round(total_repair_cost, 2),
    )