#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成三个库的 _metadata.csv：
- 服装库：追加格格服/汉服(文件名转英文关键词) + 结婚登记照(视觉描述)
- 姿态库：追加形象照-女/-男(视觉中英描述)
- 发型库：新建(视觉描述)
"""
import os, glob, re, csv, json

BASE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(BASE, "_tmp")

def load(key):
    return json.load(open(os.path.join(TMP, f"data_{key}.json"), encoding="utf-8"))

# ---------- 中文服装词 → 英文关键词 词表（长词优先） ----------
TERMS = {
    # 颜色组合
    "白粉":"white pink", "粉白":"pink white", "蓝白":"blue white", "白蓝":"white blue",
    "粉蓝":"pink blue", "蓝粉":"blue pink", "粉绿":"pink green", "绿粉":"green pink",
    "白绿":"white green", "绿白":"green white", "红白":"red white", "白红":"white red",
    "黑蓝":"black blue", "蓝黑":"blue black", "黑红":"black red", "红黑":"red black",
    "紫绿":"purple green", "绿紫":"green purple", "粉紫":"pink purple", "紫粉":"purple pink",
    "蓝紫":"blue purple", "紫蓝":"purple blue", "黄白":"yellow white", "白黄":"white yellow",
    "黄蓝":"yellow blue", "蓝黄":"blue yellow", "浅蓝":"light blue", "浅绿":"light green",
    "浅粉":"light pink", "浅紫":"light purple", "浅黄":"light yellow", "深蓝":"navy blue",
    "深红":"dark red", "深紫":"dark purple", "淡黄":"pale yellow", "淡蓝":"pale blue",
    "淡粉":"pale pink", "月白":"moon white", "米白":"ivory", "象牙":"ivory",
    # 单色
    "渐变":"gradient", "拼色":"color block", "撞色":"contrast color", "缎":"satin",
    "镶边":"trimmed edge", "滚边":"piped edge", "花卉":"floral", "花朵":"floral",
    "白色":"white", "白":"white", "粉色":"pink", "粉":"pink", "红色":"red", "红":"red",
    "蓝色":"blue", "蓝":"blue", "绿色":"green", "绿":"green", "黑色":"black", "黑":"black",
    "紫色":"purple", "紫":"purple", "黄色":"yellow", "黄":"yellow", "橙色":"orange", "橙":"orange",
    "金色":"gold", "金银":"gold silver", "银色":"silver", "灰色":"grey", "青色":"cyan",
    "咖啡":"coffee", "杏色":"apricot", "藕色":"lotus root", "香槟":"champagne",
    # 服饰类型
    "汉服":"hanfu", "旗装":"qipao cheongsam", "格格服":"qing dynasty costume",
    "唐装":"tang suit", "唐风":"tang style", "唐服":"tang suit", "唐裙":"tang skirt",
    "明制":"ming dynasty hanfu", "清汉":"qing hanfu", "战国袍":"warring states robe",
    "襦裙":"ruqun skirt", "齐胸":"chest-high", "马面裙":"mamian skirt",
    "纱衣":"gauze top", "纱裙":"gauze skirt", "轻纱":"sheer gauze", "长裙":"long skirt",
    "古装":"ancient costume", "服装":"costume", "礼服":"formal dress", "婚纱":"wedding dress",
    "交领":"cross collar", "对襟":"front opening", "圆领":"round collar",
    "广袖":"wide sleeves", "宽袖":"wide sleeves", "大袖":"wide sleeves",
    "织锦":"brocade", "锦袍":"brocade robe", "刺绣":"embroidery", "绣花":"floral embroidery",
    "花绣":"floral embroidery", "彩绣":"colorful embroidery", "印花":"printed",
    "花纹":"floral pattern", "团花":"round floral medallion", "牡丹":"peony",
    "荷花":"lotus", "莲花":"lotus", "梅花":"plum blossom", "兰花":"orchid",
    "菊花":"chrysanthemum", "蝴蝶":"butterfly", "花鸟":"flower bird",
    "毛领":"fur collar", "毛边":"fur trim", "毛饰":"fur trim", "毛裘":"fur coat",
    "珍珠":"pearls", "珠饰":"bead ornament", "流苏":"tassel", "腰带":"waist belt",
    "飘带":"ribbon", "系带":"tie strap", "蝴蝶结":"bow", "披风":"cape",
    "外套":"coat", "夹克":"jacket", "上衣":"top", "裙子":"skirt", "裤子":"pants",
    "秋日":"autumn", "冬日":"winter", "夏日":"summer", "春日":"spring",
    "新娘":"bride", "新郎":"groom", "学生":"student",
    # 扩充：裙装/款式/纹样/风格
    "蕾丝":"lace", "蓬蓬":"puffy", "碎花":"floral print", "印花":"printed",
    "连衣裙":"dress", "短裙":"mini skirt", "半身裙":"skirt", "百褶":"pleated",
    "侠客服":"wuxia costume", "侠女服":"wuxia costume", "侠客":"wuxia", "侠女":"wuxia",
    "仙裙":"fairy dress", "仙装":"fairy costume", "仙服":"fairy costume",
    "民族风":"ethnic style", "民族":"ethnic", "戏曲":"opera costume", "戏服":"opera costume",
    "仕女":"lady", "古风":"ancient style", "国风":"chinese style", "新中式":"modern chinese",
    "人鱼":"mermaid", "异域":"exotic", "闺蜜":"best friend", "新年":"new year",
    "绣袄":"embroidered jacket", "袄":"jacket", "袍":"robe", "衫":"shirt",
    "银饰":"silver jewelry", "银绣":"silver embroidery", "珠链":"bead chain",
    "点纹":"dotted pattern", "叠穿":"layered", "宝蓝":"royal blue", "冰蓝":"ice blue",
    "宝":"royal", "冰":"ice", "棕":"brown", "灰":"grey", "褐":"brown",
    "橙红":"orange red", "玫红":"rose red", "桃红":"rose pink", "藕粉":"lotus pink",
    "星空":"starry", "月亮":"moon", "凤凰":"phoenix", "龙":"dragon",
    "仙鹤":"crane", "孔雀":"peacock", "鱼":"fish", "鸟":"bird",
    "格子":"plaid", "条纹":"striped", "波点":"polka dot", "扎染":"tie dye",
    "毛呢":"woolen", "棉麻":"cotton linen", "雪纺":"chiffon", "真丝":"silk",
    "缎面":"satin", "薄纱":"tulle", "欧根纱":"organza", "织锦":"brocade",
    "改良":"modernized", "日常":"casual", "气质":"elegant", "复古":"vintage",
    "甜美":"sweet", "清冷":"cool elegant", "华丽":"gorgeous", "简约":"simple",
    "套装":"set", "两件套":"two piece set", "三件套":"three piece set",
    "披肩":"shawl", "斗篷":"cloak", "马甲":"vest", "背心":"vest",
    "高腰":"high waist", "收腰":"cinched waist", "大摆":"flared", "鱼尾":"mermaid hem",
}
# 按长度降序排列，保证长词优先匹配
SORTED_TERMS = sorted(TERMS.items(), key=lambda x: -len(x[0]))

def cn_to_en(desc):
    """把中文服装描述翻译成英文关键词串"""
    words = []
    rest = desc
    # 逐字符贪婪匹配词表
    i = 0
    consumed = set()
    matches = []
    while i < len(rest):
        best = None
        for cn, en in SORTED_TERMS:
            if rest.startswith(cn, i):
                best = (cn, en); break
        if best:
            matches.append((i, best[0], best[1]))
            i += len(best[0])
        else:
            i += 1
    # 过滤被更长词覆盖的短词
    kept = []
    for pos, cn, en in matches:
        end = pos + len(cn)
        if any(p < pos and p + len(c) >= end for p, c, e in matches):
            continue
        kept.append((pos, cn, en))
    # 去重保序：若某英文词已包含在之前词里则跳过
    for pos, cn, en in kept:
        if any(en in w or w in en for w in words):
            continue
        words.append(en)
    result = " ".join(words)
    if not result:
        return "traditional chinese costume hanfu"
    # 关键词过短（文件名信息不足）时补充通用描述
    if len(result.split()) < 2:
        return "traditional chinese costume " + result
    return result

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)

def write_csv(path, fields, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})

# ---------- 服装库 ----------
def do_costume():
    path = os.path.join(BASE, "服装库/_metadata.csv")
    fields, rows = read_csv(path)
    existing = {r["原图"] for r in rows}
    print(f"服装库原有 {len(rows)} 行")

    # 结婚登记照（视觉描述）
    wedding = load("wedding")
    idx = 0
    for f in sorted(glob.glob(os.path.join(BASE, "服装库/结婚登记照/*.jpg"))):
        fn = os.path.basename(f)
        if fn in existing: continue
        idx += 1
        rows.append({"id": f"MAR-{idx:04d}", "分类": "结婚登记照",
                     "关键词(提示词)": wedding.get(str(idx), "").strip(), "原图": fn})

    # 格格服（文件名）
    idx = 0
    for f in sorted(glob.glob(os.path.join(BASE, "服装库/格格服/*.jpg"))):
        fn = os.path.basename(f)
        if fn in existing: continue
        idx += 1
        desc = re.sub(r'^\d+_|\.jpg$', '', fn)
        rows.append({"id": f"QQ-{idx:04d}", "分类": "格格服",
                     "关键词(提示词)": cn_to_en(desc), "原图": fn})

    # 汉服（文件名）
    idx = 0
    for f in sorted(glob.glob(os.path.join(BASE, "服装库/汉服/*.jpg"))):
        fn = os.path.basename(f)
        if fn in existing: continue
        idx += 1
        desc = re.sub(r'^\d+_|\.jpg$', '', fn)
        rows.append({"id": f"HF-{idx:04d}", "分类": "汉服",
                     "关键词(提示词)": cn_to_en(desc), "原图": fn})

    write_csv(path, fields, rows)
    print(f"服装库完成: {len(rows)} 行")

# ---------- 姿态库 ----------
def do_pose():
    path = os.path.join(BASE, "姿态库/_metadata.csv")
    fields, rows = read_csv(path)
    existing = {r["原图"] for r in rows}
    print(f"姿态库原有 {len(rows)} 行")

    for cat, key, prefix in [("形象照-女", "pose_f", "POR-F"), ("形象照-男", "pose_m", "POR-M")]:
        data = load(key)
        idx = 0
        for f in sorted(glob.glob(os.path.join(BASE, f"姿态库/{cat}/*.jpg"))):
            fn = os.path.basename(f)
            if fn in existing: continue
            idx += 1
            d = data.get(str(idx), {"zh": "", "en": ""})
            rows.append({
                "id": f"{prefix}-{idx:04d}",
                "系统": cat, "分类": cat, "姿态编号": f"{idx:04d}",
                "姿态名": d["zh"][:20], "角度": "正面",
                "提示词": f"{cat} / {d['zh'][:20]}",
                "原图": fn,
                "姿态描述_中文": d["zh"],
                "姿态描述_英文": d["en"],
            })
    write_csv(path, fields, rows)
    print(f"姿态库完成: {len(rows)} 行")

# ---------- 发型库 ----------
def do_hair():
    path = os.path.join(BASE, "发型库/_metadata.csv")
    fields = ["id", "分类", "关键词(提示词)", "原图"]
    rows = []
    for cat, key, prefix in [("女士发型", "hair_w", "HAIR-W"), ("男士发型", "hair_m", "HAIR-M")]:
        data = load(key)
        idx = 0
        for f in sorted(glob.glob(os.path.join(BASE, f"发型库/{cat}/*.jpg"))):
            fn = os.path.basename(f)
            idx += 1
            rows.append({"id": f"{prefix}-{idx:04d}", "分类": cat,
                         "关键词(提示词)": data.get(str(idx), "").strip(), "原图": fn})
    write_csv(path, fields, rows)
    print(f"发型库完成: {len(rows)} 行")

if __name__ == "__main__":
    do_costume()
    do_pose()
    do_hair()
