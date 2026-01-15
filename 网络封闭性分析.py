import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import seaborn as sns

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ========== 步骤 1：导入数据，构建人物关系网络 ==========

# 读入Excel表格
df_lz = pd.read_excel("梁祝数据.xlsx")
df_lzj = pd.read_excel("朱罗数据.xlsx")

print("=" * 60)
print("《梁祝》数据概览：")
print(df_lz.head())
print(f"\n《罗密欧与朱丽叶》数据概览：")
print(df_lzj.head())
print("=" * 60)

# 构建网络图
G_lz = nx.from_pandas_edgelist(
    df_lz,
    source="人物名称",
    target="关联人物",
    edge_attr=["互动类型", "是否有效"],
    create_using=nx.Graph()
)

G_lzj = nx.from_pandas_edgelist(
    df_lzj,
    source="人物名称",
    target="关联人物",
    edge_attr=["互动类型", "是否有效"],
    create_using=nx.Graph()
)

print(f"\n《梁祝》网络节点数：{G_lz.number_of_nodes()}")
print(f"《梁祝》网络边数：{G_lz.number_of_edges()}")
print(f"《罗密欧与朱丽叶》网络节点数：{G_lzj.number_of_nodes()}")
print(f"《罗密欧与朱丽叶》网络边数：{G_lzj.number_of_edges()}")

# ========== 步骤 2：定义对立集群和爱情核心 ==========

# 梁祝：对立集群 = 祝家（士族）vs 梁家（庶族）
lz_oppose_group_1 = ["祝公远", "祝家"]  # 祝家（士族）
lz_oppose_group_2 = ["梁母", "梁家"]  # 梁家（庶族）
lz_oppose = lz_oppose_group_1 + lz_oppose_group_2
lz_core = ["梁山伯", "祝英台"]

# 罗朱：对立集群 = 蒙太古 vs 凯普莱特
lzj_oppose_group_1 = ["Montague", "Lady Montague", "Benvolio","Balthasar"]
lzj_oppose_group_2 = ["Capulet", "Paris", "Tybalt"]
lzj_oppose = lzj_oppose_group_1 + lzj_oppose_group_2
lzj_core = ["Romeo", "Juliet"]

# 定义爱情支持者（边缘调解角色）
lz_mediators = ["银心", "四九","师母","祝仆"]
lzj_mediators = ["Friar Laurence", "Friar John", "Nurse","Apothecary","Mercutio","Prince"]

lz_love_subnet = set(lz_core + lz_mediators)
lzj_love_subnet = set(lzj_core + lzj_mediators)


# ========== 步骤 3：计算核心指标 —— 跨对立集群的中间人数 ==========

def count_cross_nodes(G, core, oppose_group1, oppose_group2, mediators):
    """
    计算跨对立集群的中间人数量
    标准：节点既与对立集群1有连接，也与对立集群2有连接
    """
    cross_nodes = []

    for node in G.nodes():
        if node in core or node in oppose_group1 or node in oppose_group2:
            continue

        # 检查是否与对立集群1和2都有连接
        neighbors = set(G.neighbors(node))
        has_oppose1 = any(n in oppose_group1 for n in neighbors)
        has_oppose2 = any(n in oppose_group2 for n in neighbors)

        if has_oppose1 and has_oppose2:
            cross_nodes.append(node)

    return len(cross_nodes), cross_nodes


# 计算梁祝
lz_cross_num, lz_cross_list = count_cross_nodes(
    G_lz, lz_core, lz_oppose_group_1, lz_oppose_group_2, lz_mediators
)

# 计算罗朱
lzj_cross_num, lzj_cross_list = count_cross_nodes(
    G_lzj, lzj_core, lzj_oppose_group_1, lzj_oppose_group_2, lzj_mediators
)

print("\n" + "=" * 60)
print("【核心指标 1】跨对立集群的中间人数量")
print("=" * 60)
print(f"《梁祝》跨对立集群的中间人数：{lz_cross_num} 个")
print(f"  具体为：{lz_cross_list}")
print(f"\n《罗密欧与朱丽叶》跨对立集群的中间人数：{lzj_cross_num} 个")
print(f"  具体为：{lzj_cross_list}")


# ========== 步骤 4：计算信息通道数 ==========

def count_information_channels(G, cross_nodes, core, oppose):
    """
    计算中间人与核心人物之间的信息通道数
    标准：中间人 - 主角（爱情核心）之间的有效边数
    """
    channel_count = 0
    channels = []

    for node in cross_nodes:
        neighbors = list(G.neighbors(node))
        for neighbor in neighbors:
            if neighbor in core:
                channel_count += 1
                channels.append((node, neighbor))

    return channel_count, channels


lz_channel_num, lz_channels = count_information_channels(G_lz, lz_cross_list, lz_core, lz_oppose)
lzj_channel_num, lzj_channels = count_information_channels(G_lzj, lzj_cross_list, lzj_core, lzj_oppose)

print("\n" + "=" * 60)
print("【核心指标 2】中间人与爱情主角的信息通道数")
print("=" * 60)
print(f"《梁祝》信息通道数：{lz_channel_num} 条")
if lz_channels:
    print(f"  通道详情：{lz_channels}")
else:
    print(f"  （无跨集群通道）")

print(f"\n《罗密欧与朱丽叶》信息通道数：{lzj_channel_num} 条")
if lzj_channels:
    print(f"  通道详情：{lzj_channels}")
else:
    print(f"  （无跨集群通道）")

# ========== 步骤 5：计算网络密度和介数中心性 ==========

lz_density = nx.density(G_lz)
lzj_density = nx.density(G_lzj)

lz_betweenness = nx.betweenness_centrality(G_lz)
lzj_betweenness = nx.betweenness_centrality(G_lzj)

print("\n" + "=" * 60)
print("【指标 3】网络密度（值越高越开放，越低越封闭）")
print("=" * 60)
print(f"《梁祝》网络密度：{lz_density:.4f}")
print(f"《罗密欧与朱丽叶》网络密度：{lzj_density:.4f}")

print("\n" + "=" * 60)
print("【指标 4】关键中间人排序（介数中心性）")
print("=" * 60)
print("《梁祝》关键中间人：")
lz_top_between = sorted(lz_betweenness.items(), key=lambda x: x[1], reverse=True)[:5]
for person, score in lz_top_between:
    print(f"  {person}: {score:.4f}")

print("\n《罗密欧与朱丽叶》关键中间人：")
lzj_top_between = sorted(lzj_betweenness.items(), key=lambda x: x[1], reverse=True)[:5]
for person, score in lzj_top_between:
    print(f"  {person}: {score:.4f}")


# ========== 步骤 6：计算爱情子网络的封闭性指数 ==========

def calculate_closure_index(G, core, oppose, cross_nodes, channel_num):
    """
    计算爱情网络的封闭性指数
    指数越高，网络越封闭；指数越低，网络越开放

    封闭性指数 = (1 - 中间人数/总节点数) * (1 - 信息通道数/潜在通道数)
    """
    total_nodes = G.number_of_nodes()
    potential_channels = len(cross_nodes) * len(core)  # 理论最大通道数

    if potential_channels == 0:
        closure_index = 1.0  # 完全封闭
    else:
        mediator_ratio = 1 - (len(cross_nodes) / total_nodes) if total_nodes > 0 else 1
        channel_ratio = 1 - (channel_num / potential_channels)
        closure_index = mediator_ratio * channel_ratio

    return closure_index


lz_closure = calculate_closure_index(G_lz, lz_core, lz_oppose, lz_cross_list, lz_channel_num)
lzj_closure = calculate_closure_index(G_lzj, lzj_core, lzj_oppose, lzj_cross_list, lzj_channel_num)

print("\n" + "=" * 60)
print("【综合指标】爱情网络封闭性指数（0-1，越高越封闭）")
print("=" * 60)
print(f"《梁祝》封闭性指数：{lz_closure:.4f}")
print(f"《罗密欧与朱丽叶》封闭性指数：{lzj_closure:.4f}")

if lz_closure > lzj_closure:
    print(f"\n结论：《梁祝》爱情圈子更封闭（差异值：{lz_closure - lzj_closure:.4f}）")
else:
    print(f"\n结论：《罗密欧与朱丽叶》爱情圈子更封闭（差异值：{lzj_closure - lz_closure:.4f}）")

# ========== 步骤 7：数据可视化 ==========

fig = plt.figure(figsize=(16, 12))

# 1. 网络结构对比图
ax1 = plt.subplot(2, 3, 1)
pos_lz = nx.spring_layout(G_lz, k=2, iterations=50)
nx.draw_networkx_nodes(G_lz, pos_lz, node_color="lightblue", node_size=500, ax=ax1)
nx.draw_networkx_edges(G_lz, pos_lz, alpha=0.5, ax=ax1)
nx.draw_networkx_labels(G_lz, pos_lz, font_size=8, ax=ax1)
ax1.set_title("《梁祝》人物关系网络", fontsize=12, fontweight='bold')
ax1.axis('off')

ax2 = plt.subplot(2, 3, 2)
pos_lzj = nx.spring_layout(G_lzj, k=2, iterations=50)
nx.draw_networkx_nodes(G_lzj, pos_lzj, node_color="lightpink", node_size=500, ax=ax2)
nx.draw_networkx_edges(G_lzj, pos_lzj, alpha=0.5, ax=ax2)
nx.draw_networkx_labels(G_lzj, pos_lzj, font_size=8, ax=ax2)
ax2.set_title("《罗密欧与朱丽叶》人物关系网络", fontsize=12, fontweight='bold')
ax2.axis('off')

# 2. 中间人数量对比
ax3 = plt.subplot(2, 3, 3)
works = ["《梁祝》", "《罗朱》"]
mediator_nums = [lz_cross_num, lzj_cross_num]
colors = ["#87CEEB", "#FFB6C1"]
bars = ax3.bar(works, mediator_nums, color=colors, edgecolor='black', linewidth=2)
ax3.set_ylabel("中间人数量（个）", fontsize=11)
ax3.set_title("跨对立集群的中间人数对比", fontsize=12, fontweight='bold')
ax3.set_ylim(0, max(mediator_nums) + 2)
for i, (bar, num) in enumerate(zip(bars, mediator_nums)):
    ax3.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
             str(num), ha='center', va='bottom', fontsize=12, fontweight='bold')

# 3. 信息通道数对比
ax4 = plt.subplot(2, 3, 4)
channel_nums = [lz_channel_num, lzj_channel_num]
bars = ax4.bar(works, channel_nums, color=colors, edgecolor='black', linewidth=2)
ax4.set_ylabel("信息通道数（条）", fontsize=11)
ax4.set_title("中间人与爱情主角的信息通道数对比", fontsize=12, fontweight='bold')
ax4.set_ylim(0, max(channel_nums) + 2)
for i, (bar, num) in enumerate(zip(bars, channel_nums)):
    ax4.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
             str(num), ha='center', va='bottom', fontsize=12, fontweight='bold')

# 4. 网络密度对比
ax5 = plt.subplot(2, 3, 5)
densities = [lz_density, lzj_density]
bars = ax5.bar(works, densities, color=colors, edgecolor='black', linewidth=2)
ax5.set_ylabel("网络密度", fontsize=11)
ax5.set_title("网络密度对比（值越低越封闭）", fontsize=12, fontweight='bold')
ax5.set_ylim(0, max(densities) * 1.2)
for i, (bar, density) in enumerate(zip(bars, densities)):
    ax5.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
             f'{density:.4f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 5. 封闭性指数对比（核心结果）
ax6 = plt.subplot(2, 3, 6)
closures = [lz_closure, lzj_closure]
bars = ax6.bar(works, closures, color=colors, edgecolor='black', linewidth=2)
ax6.set_ylabel("封闭性指数", fontsize=11)
ax6.set_title("爱情网络封闭性指数对比\n（0-1，越高越封闭）", fontsize=12, fontweight='bold')
ax6.set_ylim(0, 1.0)
for i, (bar, closure) in enumerate(zip(bars, closures)):
    ax6.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.03,
             f'{closure:.4f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig("爱情网络封闭性分析.png", dpi=300, bbox_inches='tight')
plt.show()

# ========== 步骤 8：生成总结报告 ==========

print("\n" + "=" * 60)
print("【最终研究结论】")
print("=" * 60)

summary = f"""
1. 中间人数量差异：
   - 《梁祝》：{lz_cross_num} 个跨对立集群的中间人
   - 《罗朱》：{lzj_cross_num} 个跨对立集群的中间人

2. 信息通道差异：
   - 《梁祝》：{lz_channel_num} 条信息通道
   - 《罗朱》：{lzj_channel_num} 条信息通道

3. 网络封闭程度（密度指标）：
   - 《梁祝》密度：{lz_density:.4f}（较为封闭）
   - 《罗朱》密度：{lzj_density:.4f}（较为封闭）

4. 综合封闭性指数：
   - 《梁祝》：{lz_closure:.4f}
   - 《罗朱》：{lzj_closure:.4f}
"""

print(summary)

# 保存详细报告到文件
with open("爱情网络分析报告.txt", "w", encoding="utf-8") as f:
    f.write("爱情网络的'封闭性'差异与悲剧必然性\n")
    f.write("——《梁祝》与《罗密欧与朱丽叶》的对立集群分析\n\n")
    f.write(summary)
    f.write("\n\n详细数据：\n")
    f.write(f"梁祝中间人列表：{lz_cross_list}\n")
    f.write(f"罗朱中间人列表：{lzj_cross_list}\n")

print("\n✓ 可视化图已保存为：爱情网络封闭性分析.png")
print("✓ 详细报告已保存为：爱情网络分析报告.txt")