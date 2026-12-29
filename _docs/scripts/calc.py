"""通信料金の試算とグラフ出力。使い方: python3 _docs/scripts/calc.py（グラフにはmatplotlibが必要）
1TB=1024GB、1か月=730時間。GBとGiBは同じ量として扱う。"""
import csv, collections, pathlib
DOCS = pathlib.Path(__file__).resolve().parents[1]  # _docs/
H, TB = 730, 1024
CL = ["AWS", "Azure", "GCP", "OCI"]
P = collections.defaultdict(list)
for r in csv.DictReader(open(DOCS.parent / "prices.csv", encoding="utf-8-sig")):
    P[r["cloud"], r["item"]].append((float(r["tier_from"]), float(r["price_usd"])))

def p(c, k):
    assert len(P[c, k]) == 1, (c, k)
    return P[c, k][0][1]

def tier(c, k, v):
    t = sorted(P[c, k]); assert t, (c, k)
    return sum(max(0, min(v, t[i + 1][0] if i + 1 < len(t) else 1e18) - f) * x for i, (f, x) in enumerate(t))

def lb(c, gb):
    """L7ロードバランサー1台。通信は1か月に均等に流れると仮定"""
    if c == "GCP": return H * p(c, "lb_hour") + gb * p(c, "lb_gb")
    if c == "OCI": return tier(c, "lb_hour", H) + tier(c, "lb_mbps_hour", H * max(10, gb * 8000 / (H * 3600)))
    return H * p(c, "lb_hour") + gb * p(c, "lb_unit_hour")

def small(c, gb):
    return {"インターネット送信": tier(c, "egress", gb), "IPv4": H * p(c, "ipv4_hour")}

def business(c, gb):  # 送信1 : AZ間5 : NAT 1、VM 4台
    az, nat = gb * 5, gb
    ips = {"AWS": 4, "Azure": 2, "GCP": 1, "OCI": 2}[c]
    nh = {"AWS": lambda: 2 * p(c, "nat_hour"), "GCP": lambda: 4 * p(c, "nat_vm_hour")}.get(c, lambda: p(c, "nat_hour"))()
    return {"インターネット送信": tier(c, "egress", gb), "AZ間": az * p(c, "inter_az") * (2 if c == "AWS" else 1),
            "NAT": H * nh + nat * p(c, "nat_gb"), "ロードバランサー": lb(c, gb), "IPv4": ips * H * p(c, "ipv4_hour")}

def peering(c, gb):  # 半分がAZまたぎ
    k = 2 if c in ("AWS", "Azure") else 1
    return {"VPC間": gb / 2 * k * (p(c, "peer_same_az") + p(c, "peer_cross_az"))}

def hub(c, gb):  # VPC 3つ
    fix = H * (p(c, "hub_hour") if c == "Azure" else 3 * p(c, "hub_attach_hour"))
    return {"固定費": fix, "処理量": gb * p(c, "hub_gb"), "ピアリング": gb * 2 * p(c, "peer_same_az") if c == "Azure" else 0}

def direct(c, gb):
    return {"インターネット送信": tier(c, "egress", gb)}

def cdn(c, gb):  # 平均1MB/件、キャッシュミス5%。OCIは比較用に直接配信
    if c == "OCI": return direct(c, gb)
    d = {"配信": tier(c, "cdn", gb), "リクエスト": tier(c, "cdn_req", gb * 1024 / 1e4)}
    if c == "Azure": d["基本料金"] = p(c, "cdn_month")
    if c == "GCP": d["キャッシュフィル"] = gb * .05 * p(c, "cdn_fill"); d["転送ルール"] = H * p(c, "lb_hour")
    return d

def hybrid(c, gb):  # 専用線1Gbps×1、リージョン間は専用線の半分。AzureはグローバルVNet Peering（送信側と受信側の両方で課金）
    port = p(c, "ded_1g_month") if c == "Azure" else H * p(c, "ded_1g_hour")
    return {"専用線ポート": port, "接続ゲートウェイ": H * p(c, "ded_gw_hour") if c == "Azure" else 0,
            "専用線の送信": gb * p(c, "ded_gb"), "リージョン間": gb / 2 * 2 * p(c, "inter_region_peer") if c == "Azure" else tier(c, "inter_region", gb / 2)}

SC = [("small", "小規模Web", small, 100, 1024), ("business", "マルチAZの業務システム", business, 1 * TB, 10 * TB),
      ("peering", "複数VPC（ピアリング）", peering, 10 * TB, 50 * TB), ("hub", "複数VPC（ハブ経由）", hub, 10 * TB, 50 * TB),
      ("direct", "大容量配信（直接）", direct, 50 * TB, 100 * TB), ("cdn", "大容量配信（CDN）", cdn, 50 * TB, 100 * TB),
      ("hybrid", "オンプレ接続＋DR", hybrid, 10 * TB, 50 * TB)]
tot = lambda f, c, v: sum(f(c, v).values())

def report():
    for _, n, f, b, m in SC:
        print(f"\n■{n} 基準{b}GB")
        for c in CL: print(f"  {c:5} ${tot(f, c, b):>9,.2f}  最大時 ${tot(f, c, m):>9,.2f}  ", {k: round(x, 2) for k, x in f(c, b).items()})
        N = 5000
        for i, a in enumerate(CL):
            for z in CL[i + 1:]:
                d = [tot(f, a, m * j / N) - tot(f, z, m * j / N) for j in range(1, N + 1)]
                x = [round(m * j / N) for j in range(1, N) if d[j - 1] * d[j] < 0]
                if x: print("  交差", a, z, x)

if __name__ == "__main__":
    report()
    import charts; charts.main()
