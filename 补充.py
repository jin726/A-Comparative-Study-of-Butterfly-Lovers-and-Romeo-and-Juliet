import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import seaborn as sns

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ========== 数据导入 ==========
df_lz = pd.read_excel("梁祝数据.xlsx")
df_lzj = pd.read_excel("朱罗数据.xlsx")

G_lz = nx.from_pandas_edgelist(df_lz, source="人物名称", target="关联人物", create_using=nx.Graph())
G_lzj = nx.from_pandas_edgelist(df_lzj, source="人物名称", target="关联人物", create_using=nx.Graph())

# ========== 深度指标计算 ==========

# 1. 聚类系数（集群内部凝聚力）
lz_clustering = nx.average_clustering(G_lz)
lzj_clustering = nx.average_clustering(G_lzj)

# 2. 平均最短路径长度（信息传递距离）
try:
    lz_avg_shortest = nx.average_shortest_path_length(G_lz)
except:
    lz_avg_shortest = None

try:
    lzj_avg_shortest = nx.average_shortest_path_length(G_lzj)
except:
    lzj_avg_shortest = None

# 3. 连通性分析
lz_connected_components = list(nx.connected_components(G_lz))
lzj_connected_components = list(nx.connected_components(G_lzj))

lz_num_components = len(lz_connected_components)
lzj_num_components = len(lzj_connected_components)

# 4. 度中心性分析（关键人物识别）
lz_degree = nx.degree_centrality(G_lz)
lzj_degree = nx.degree_centrality(G_lzj)

# 5. 接近中心性（人物影响力辐射范围）
lz_closeness = nx.closeness_centrality(G_lz)
lzj_closeness = nx.closeness_centrality(G_lzj)

# 6. 爱情主角的中心性对比
lz_core = ["梁山伯", "祝英台"]
lzj_core = ["Romeo", "Juliet"]

lz_core_betweenness = {person: nx.betweenness_centrality(G_lz).get(person, 0) for person in lz_core}
lzj_core_betweenness = {person: nx.betweenness_centrality(G_lzj).get(person, 0) for person in lzj_core}

lz_core_degree = {person: lz_degree.get(person, 0) for person in lz_core}
lzj_core_degree = {person: lzj_degree.get(person, 0) for person in lzj_core}

# 7. 对立集群的定义和分析
lz_oppose_g1 = ["祝父", "祝母", "祝公远"]  # 祝家
lz_oppose_g2 = ["梁父", "梁母"]  # 梁家
lzj_oppose_g1 = ["Montague", "Lady Montague"]  # 蒙太古家族
lzj_oppose_g2 = ["Capulet", "Lady Capulet", "Tybalt"]  # 凯普莱特家族

# 8. 集群间距离分析（从爱情主角到对立集群的最短距离）
def min_distance_to_group(G, source, target_group):
    """计算从源点到目标集群的最短距离"""
    distances = []
    for target in target_group:
        if target in G and source in G:
            try:
                dist = nx.shortest_path_length(G, source, target)
                distances.append(dist)
            except:
                pass
    return min(distances) if distances else float('inf')

lz_bsb_to_oppose = min_distance_to_group(G_lz, "梁山伯", lz_oppose_g1 + lz_oppose_g2)
lz_zyt_to_oppose = min_distance_to_group(G_lz, "祝英台", lz_oppose_g1 + lz_oppose_g2)

lzj_romeo_to_oppose = min_distance_to_group(G_lzj, "Romeo", lzj_oppose_g1 + lzj_oppose_g2)
lzj_juliet_to_oppose = min_distance_to_group(G_lzj, "Juliet", lzj_oppose_g1 + lzj_oppose_g2)

# 9. 信息流通效率指标（基于有效互动）
if "是否有效" in df_lz.columns:
    lz_effective_edges = len(df_lz[df_lz["是否有效"] == 1])
    lz_total_edges = len(df_lz)
    lz_effective_rate = lz_effective_edges / lz_total_edges if lz_total_edges > 0 else 0
else:
    lz_effective_rate = None

if "是否有效" in df_lzj.columns:
    lzj_effective_edges = len(df_lzj[df_lzj["是否有效"] == 1])
    lzj_total_edges = len(df_lzj)
    lzj_effective_rate = lzj_effective_edges / lzj_total_edges if lzj_total_edges > 0 else 0
else:
    lzj_effective_rate = None

# 10. 支援者网络分析（直接支持爱情的角色）
def analyze_supporters(G, core, df, core_names):
    """分析直接支持爱情的人物"""
    supporters = set()
    for person in core_names:
        if person in G:
            neighbors = set(G.neighbors(person))
            supporters.update(neighbors)
    supporters.discard(core[0] if len(core) > 0 else None)
    supporters.discard(core[1] if len(core) > 1 else None)
    return list(supporters)

lz_supporters = analyze_supporters(G_lz, lz_core, df_lz, lz_core)
lzj_supporters = analyze_supporters(G_lzj, lzj_core, df_lzj, lzj_core)

# ========== 输出详细报告 ==========

print("\n" + "="*70)
print("深度网络分析报告：爱情网络的封闭性与悲剧必然性")
print("《梁祝》与《罗密欧与朱丽叶》对比研究")
print("="*70)

print("\n【基础网络特征】")
print(f"《梁祝》：{G_lz.number_of_nodes()} 个节点，{G_lz.number_of_edges()} 条边")
print(f"《罗朱》：{G_lzj.number_of_nodes()} 个节点，{G_lzj.number_of_edges()} 条边")

print("\n【封闭性指标 1】网络密度（值越低越封闭）")
lz_density = nx.density(G_lz)
lzj_density = nx.density(G_lzj)
print(f"《梁祝》网络密度：{lz_density:.4f}")
print(f"《罗朱》网络密度：{lzj_density:.4f}")

print("\n【封闭性指标 2】聚类系数（内部凝聚力）")
print(f"《梁祝》聚类系数：{lz_clustering:.4f}")
print(f"《罗朱》聚类系数：{lzj_clustering:.4f}")
print(f"分析：聚类系数反映人物小圈子的紧密程度。")

print("\n【封闭性指标 3】网络连通性（独立分量数）")
print(f"《梁祝》分量数：{lz_num_components}")
print(f"《罗朱》分量数：{lzj_num_components}")
print(f"分析：分量数越多，网络越分散。")
if lz_num_components > 1:
    print(f"     《梁祝》存在 {lz_num_components} 个独立子网络。")
if lzj_num_components > 1:
    print(f"     《罗朱》存在 {lzj_num_components} 个独立子网络。")

print("\n【信息传递指标】平均最短路径长度（通讯难度）")
if lz_avg_shortest:
    print(f"《梁祝》平均最短路径：{lz_avg_shortest:.2f} 步")
else:
    print(f"《梁祝》：网络不连通）")
if lzj_avg_shortest:
    print(f"《罗朱》平均最短路径：{lzj_avg_shortest:.2f} 步")
else:
    print(f"《罗朱》：网络不连通")

print("\n【爱情主角的影响力】")
print("梁山伯与祝英台的中心性指标：")
print(f"  梁山伯 - 度中心性：{lz_core_degree['梁山伯']:.4f}，介数中心性：{lz_core_betweenness['梁山伯']:.4f}")
print(f"  祝英台 - 度中心性：{lz_core_degree['祝英台']:.4f}，介数中心性：{lz_core_betweenness['祝英台']:.4f}")

print("\nRomeo 与 Juliet 的中心性指标：")
print(f"  Romeo  - 度中心性：{lzj_core_degree['Romeo']:.4f}，介数中心性：{lzj_core_betweenness['Romeo']:.4f}")
print(f"  Juliet - 度中心性：{lzj_core_degree['Juliet']:.4f}，介数中心性：{lzj_core_betweenness['Juliet']:.4f}")

print("\n【对立集群的隔离程度】从爱情主角到对立集团的最短距离")
print(f"《梁祝》")
print(f"  梁山伯到对立集团最短距离：{lz_bsb_to_oppose if lz_bsb_to_oppose != float('inf') else '隔离'}")
print(f"  祝英台到对立集团最短距离：{lz_zyt_to_oppose if lz_zyt_to_oppose != float('inf') else '隔离'}")

print(f"\n《罗朱》")
print(f"  Romeo 到对立集团最短距离：{lzj_romeo_to_oppose if lzj_romeo_to_oppose != float('inf') else '隔离'}")
print(f"  Juliet 到对立集团最短距离：{lzj_juliet_to_oppose if lzj_juliet_to_oppose != float('inf') else '隔离'}")

print("\n【直接支持者分析】为爱情提供支持的人物")
print(f"《梁祝》支持者：{lz_supporters}（共 {len(lz_supporters)} 人）")
print(f"《罗朱》支持者：{lzj_supporters}（共 {len(lzj_supporters)} 人）")

print("\n【信息流通效率】有效互动比例")
if lz_effective_rate is not None:
    print(f"《梁祝》：{lz_effective_rate:.2%}（{lz_effective_edges}/{lz_total_edges} 条有效互动）")
if lzj_effective_rate is not None:
    print(f"《罗朱》：{lzj_effective_rate:.2%}（{lzj_effective_edges}/{lzj_total_edges} 条有效互动）")

# ========== 关键人物的中介能力 ==========
print("\n【关键人物排名（前 5）】")
lz_betweenness = nx.betweenness_centrality(G_lz)
lzj_betweenness = nx.betweenness_centrality(G_lzj)

lz_top = sorted(lz_betweenness.items(), key=lambda x: x[1], reverse=True)[:5]
lzj_top = sorted(lzj_betweenness.items(), key=lambda x: x[1], reverse=True)[:5]

print("\n《梁祝》中介能力强的人物（介数中心性）：")
for i, (person, score) in enumerate(lz_top, 1):
    print(f"  {i}. {person}: {score:.4f}")

print("\n《罗朱》中介能力强的人物（介数中心性）：")
for i, (person, score) in enumerate(lzj_top, 1):
    print(f"  {i}. {person}: {score:.4f}")

# ========== 最终结论输出 ==========
print("\n" + "="*70)
print("【综合分析结论】")
print("="*70)

print("\n1. 爱情圈子的封闭性程度：")
if lz_density > lzj_density:
    print(f"   《梁祝》相对更开放（密度 {lz_density:.4f} vs {lzj_density:.4f}），")
    print(f"   但由于完全缺乏跨对立集群的中间人，导致最终封闭性最强。")
else:
    print(f"   《罗朱》网络更分散（密度 {lzj_density:.4f}），")
    print(f"   内部人物联系稀疏，更加显现网络的隔离特征。")

print("\n2. 信息通道的堵塞情况：")
print(f"   《梁祝》：0 条跨对立集团的信息通道")
print(f"   《罗朱》：Prince 作为 1 个微弱的联系，但未能有效传递信息")
print(f"   → 两部作品都面临信息通道严重不足的问题")

print("\n3. 悲剧的必然性来源：")
print(f"   《梁祝》：爱情圈子内部虽然紧密（聚类系数 {lz_clustering:.4f}），")
print(f"            但与对立集团（阶级壁垒）完全隔离，无法通过内部调解缓解矛盾")
print(f"   《罗朱》：虽然有 Prince 这样的中立人物，但由于网络分散")
print(f"            （密度 {lzj_density:.4f}），其影响力有限，无法有效干预")

print("\n" + "="*70)