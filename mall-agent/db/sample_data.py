import logging
from decimal import Decimal

logger = logging.getLogger(__name__)

# Built-in sample product data, used when MySQL is unavailable.
# Covers common e-commerce categories for demo purposes.
SAMPLE_PRODUCTS = [
    {"id": 1, "name": "索尼 WH-1000XM5 无线降噪耳机", "sub_title": "行业标杆级降噪，30小时续航", "keywords": "蓝牙耳机,降噪耳机,索尼,头戴式", "brand_name": "索尼", "category_name": "耳机", "price": 2499.00, "stock": 120, "sales": 3560, "pic": ""},
    {"id": 2, "name": "AirPods Pro 第二代", "sub_title": "自适应降噪，个性化空间音频", "keywords": "蓝牙耳机,降噪耳机,苹果,入耳式", "brand_name": "苹果", "category_name": "耳机", "price": 1899.00, "stock": 200, "sales": 8920, "pic": ""},
    {"id": 3, "name": "华为 FreeBuds Pro 3", "sub_title": "智慧动态降噪，星闪连接", "keywords": "蓝牙耳机,降噪耳机,华为,入耳式", "brand_name": "华为", "category_name": "耳机", "price": 1499.00, "stock": 85, "sales": 4210, "pic": ""},
    {"id": 4, "name": "漫步者 NeoBuds Pro 2", "sub_title": "Hi-Res认证，数字分频技术", "keywords": "蓝牙耳机,降噪耳机,漫步者,入耳式", "brand_name": "漫步者", "category_name": "耳机", "price": 899.00, "stock": 150, "sales": 2340, "pic": ""},
    {"id": 5, "name": "小米 Buds 4 Pro", "sub_title": "独立空间音频，59ms低延迟", "keywords": "蓝牙耳机,降噪耳机,小米,入耳式", "brand_name": "小米", "category_name": "耳机", "price": 1099.00, "stock": 90, "sales": 5670, "pic": ""},
    {"id": 6, "name": "OPPO Enco X2", "sub_title": "双单元同轴，北欧联合调音", "keywords": "蓝牙耳机,降噪耳机,OPPO,入耳式", "brand_name": "OPPO", "category_name": "耳机", "price": 799.00, "stock": 60, "sales": 1890, "pic": ""},
    {"id": 7, "name": "韶音 OpenRun Pro 骨传导耳机", "sub_title": "不入耳设计，运动专用", "keywords": "蓝牙耳机,骨传导,韶音,运动耳机", "brand_name": "韶音", "category_name": "耳机", "price": 1098.00, "stock": 45, "sales": 1230, "pic": ""},
    {"id": 8, "name": "Bose QC45 头戴式降噪耳机", "sub_title": "消噪技术，24小时续航", "keywords": "蓝牙耳机,降噪耳机,Bose,头戴式", "brand_name": "Bose", "category_name": "耳机", "price": 2299.00, "stock": 75, "sales": 2890, "pic": ""},
    {"id": 9, "name": "Marshall Motif II ANC 真无线", "sub_title": "摇滚之声，经典外观", "keywords": "蓝牙耳机,降噪耳机,Marshall,入耳式,复古", "brand_name": "Marshall", "category_name": "耳机", "price": 1599.00, "stock": 40, "sales": 780, "pic": ""},
    {"id": 10, "name": "JBL T770NC 头戴式降噪耳机", "sub_title": "Pure Bass音效，轻量化设计", "keywords": "蓝牙耳机,降噪耳机,JBL,头戴式", "brand_name": "JBL", "category_name": "耳机", "price": 499.00, "stock": 180, "sales": 4560, "pic": ""},
    {"id": 11, "name": "iPhone 15 Pro Max 256GB", "sub_title": "A17 Pro芯片，钛金属设计", "keywords": "手机,iPhone,苹果,旗舰", "brand_name": "苹果", "category_name": "手机", "price": 9999.00, "stock": 50, "sales": 15200, "pic": ""},
    {"id": 12, "name": "华为 Mate 60 Pro", "sub_title": "卫星通话，超可靠玄武架构", "keywords": "手机,华为,卫星通话,国产旗舰", "brand_name": "华为", "category_name": "手机", "price": 6999.00, "stock": 30, "sales": 9800, "pic": ""},
    {"id": 13, "name": "小米 14 Pro", "sub_title": "骁龙8Gen3，徕卡光学镜头", "keywords": "手机,小米,骁龙,徕卡", "brand_name": "小米", "category_name": "手机", "price": 4999.00, "stock": 100, "sales": 11200, "pic": ""},
    {"id": 14, "name": "OPPO Find X7 Ultra", "sub_title": "双潜望四摄影，哈苏联名", "keywords": "手机,OPPO,拍照,哈苏", "brand_name": "OPPO", "category_name": "手机", "price": 5999.00, "stock": 60, "sales": 5600, "pic": ""},
    {"id": 15, "name": "vivo X100 Pro", "sub_title": "蔡司APO超级长焦，蓝晶芯片", "keywords": "手机,vivo,拍照,蔡司", "brand_name": "vivo", "category_name": "手机", "price": 4999.00, "stock": 80, "sales": 6700, "pic": ""},
    {"id": 16, "name": "三星 Galaxy S24 Ultra", "sub_title": "钛金属框架，AI智能手机", "keywords": "手机,三星,AI,旗舰", "brand_name": "三星", "category_name": "手机", "price": 9699.00, "stock": 40, "sales": 3400, "pic": ""},
    {"id": 17, "name": "Redmi K70 Pro", "sub_title": "骁龙8Gen3，性价比旗舰", "keywords": "手机,Redmi,性价比,骁龙", "brand_name": "Redmi", "category_name": "手机", "price": 3299.00, "stock": 200, "sales": 18900, "pic": ""},
    {"id": 18, "name": "荣耀 Magic6 Pro", "sub_title": "单反级鹰眼相机，青海湖电池", "keywords": "手机,荣耀,拍照,长续航", "brand_name": "荣耀", "category_name": "手机", "price": 5699.00, "stock": 55, "sales": 4300, "pic": ""},
    {"id": 19, "name": "一加 12", "sub_title": "2K东方屏，哈苏全焦段影像", "keywords": "手机,一加,2K,哈苏", "brand_name": "一加", "category_name": "手机", "price": 4799.00, "stock": 70, "sales": 3900, "pic": ""},
    {"id": 20, "name": "MacBook Pro 14英寸 M3 Pro", "sub_title": "18小时续航，Liquid Retina XDR屏", "keywords": "笔记本,MacBook,苹果,M3,办公", "brand_name": "苹果", "category_name": "笔记本", "price": 14999.00, "stock": 25, "sales": 3200, "pic": ""},
    {"id": 21, "name": "华为 MateBook X Pro 2024", "sub_title": "980g超轻，3.1K OLED屏", "keywords": "笔记本,华为,轻薄,OLED", "brand_name": "华为", "category_name": "笔记本", "price": 8999.00, "stock": 35, "sales": 2800, "pic": ""},
    {"id": 22, "name": "小米笔记本 Pro 16 2024", "sub_title": "i7-14650HX，RTX4060独显", "keywords": "笔记本,小米,独显,高性能", "brand_name": "小米", "category_name": "笔记本", "price": 7999.00, "stock": 40, "sales": 2100, "pic": ""},
    {"id": 23, "name": "联想 ThinkPad X1 Carbon Gen 12", "sub_title": "商务旗舰，14英寸2.8K屏", "keywords": "笔记本,联想,ThinkPad,商务", "brand_name": "联想", "category_name": "笔记本", "price": 10999.00, "stock": 20, "sales": 1500, "pic": ""},
    {"id": 24, "name": "戴尔 XPS 14 2024", "sub_title": "无限触控板，OLED触屏", "keywords": "笔记本,戴尔,XPS,轻薄", "brand_name": "戴尔", "category_name": "笔记本", "price": 12999.00, "stock": 15, "sales": 890, "pic": ""},
    {"id": 25, "name": "华硕 ROG 幻16 Air", "sub_title": "RTX4070，240Hz星云屏", "keywords": "笔记本,华硕,ROG,游戏本", "brand_name": "华硕", "category_name": "笔记本", "price": 11999.00, "stock": 30, "sales": 1800, "pic": ""},
    {"id": 26, "name": "Apple Watch Series 9", "sub_title": "S9芯片，双指互点手势", "keywords": "手表,智能手表,苹果,健康", "brand_name": "苹果", "category_name": "智能手表", "price": 2999.00, "stock": 100, "sales": 7800, "pic": ""},
    {"id": 27, "name": "华为 Watch GT 4", "sub_title": "46mm，14天续航，高尔夫模式", "keywords": "手表,智能手表,华为,长续航", "brand_name": "华为", "category_name": "智能手表", "price": 1488.00, "stock": 80, "sales": 5600, "pic": ""},
    {"id": 28, "name": "小米手表 S3", "sub_title": "1.43英寸AMOLED，eSIM独立通话", "keywords": "手表,智能手表,小米,eSIM", "brand_name": "小米", "category_name": "智能手表", "price": 799.00, "stock": 120, "sales": 3200, "pic": ""},
    {"id": 29, "name": "iPad Air M2 11英寸", "sub_title": "M2芯片，全面屏设计", "keywords": "平板,iPad,苹果,学习,绘画", "brand_name": "苹果", "category_name": "平板", "price": 4799.00, "stock": 60, "sales": 4500, "pic": ""},
    {"id": 30, "name": "华为 MatePad Pro 13.2", "sub_title": "OLED柔性屏，天生会画", "keywords": "平板,华为,OLED,绘画", "brand_name": "华为", "category_name": "平板", "price": 5299.00, "stock": 45, "sales": 2300, "pic": ""},
    {"id": 31, "name": "iPad Pro M4 11英寸", "sub_title": "M4芯片，超XDR显示屏", "keywords": "平板,iPad Pro,苹果,M4,专业", "brand_name": "苹果", "category_name": "平板", "price": 6799.00, "stock": 25, "sales": 1200, "pic": ""},
    {"id": 32, "name": "小米平板 6S Pro 12.4", "sub_title": "骁龙8Gen2，120W快充", "keywords": "平板,小米,安卓,办公", "brand_name": "小米", "category_name": "平板", "price": 3299.00, "stock": 50, "sales": 2800, "pic": ""},
    {"id": 33, "name": "佳能 EOS R6 Mark II", "sub_title": "2420万像素，40张/秒连拍", "keywords": "相机,微单,佳能,全画幅,摄影", "brand_name": "佳能", "category_name": "相机", "price": 15999.00, "stock": 10, "sales": 560, "pic": ""},
    {"id": 34, "name": "索尼 A7M4 全画幅微单", "sub_title": "3300万像素，实时追踪对焦", "keywords": "相机,微单,索尼,全画幅,视频", "brand_name": "索尼", "category_name": "相机", "price": 16499.00, "stock": 8, "sales": 480, "pic": ""},
    {"id": 35, "name": "大疆 Osmo Pocket 3", "sub_title": "1英寸CMOS，三轴云台，vlog神器", "keywords": "相机,运动相机,大疆,vlog,口袋", "brand_name": "大疆", "category_name": "相机", "price": 3499.00, "stock": 30, "sales": 3200, "pic": ""},
    {"id": 36, "name": "任天堂 Switch OLED", "sub_title": "7英寸OLED屏，多模式畅玩", "keywords": "游戏机,Switch,任天堂,体感,合家欢", "brand_name": "任天堂", "category_name": "游戏机", "price": 1999.00, "stock": 90, "sales": 15000, "pic": ""},
    {"id": 37, "name": "索尼 PS5 光驱版", "sub_title": "次世代游戏主机，DualSense手柄", "keywords": "游戏机,PS5,索尼,次世代,4K", "brand_name": "索尼", "category_name": "游戏机", "price": 3899.00, "stock": 20, "sales": 6700, "pic": ""},
    {"id": 38, "name": "微软 Xbox Series X", "sub_title": "12TFLOPS，1TB SSD，4K120帧", "keywords": "游戏机,Xbox,微软,GamePass", "brand_name": "微软", "category_name": "游戏机", "price": 3899.00, "stock": 25, "sales": 2300, "pic": ""},
    {"id": 39, "name": "Steam Deck OLED 512GB", "sub_title": "掌上PC游戏，7.4英寸OLED", "keywords": "游戏机,Steam,掌机,PC游戏", "brand_name": "Valve", "category_name": "游戏机", "price": 3499.00, "stock": 15, "sales": 1200, "pic": ""},
    {"id": 40, "name": "戴森 V15 Detect 无绳吸尘器", "sub_title": "激光探测微尘，数显LCD屏", "keywords": "家电,吸尘器,戴森,无线", "brand_name": "戴森", "category_name": "家电", "price": 4990.00, "stock": 30, "sales": 2100, "pic": ""},
    {"id": 41, "name": "科沃斯 X2 COMBO 扫拖机器人", "sub_title": "全能基站，自动集尘热水洗", "keywords": "家电,扫地机器人,科沃斯,智能", "brand_name": "科沃斯", "category_name": "家电", "price": 4999.00, "stock": 25, "sales": 1800, "pic": ""},
    {"id": 42, "name": "小米米家空气净化器 4 Pro", "sub_title": "CADR 500m³/h，除甲醛", "keywords": "家电,空气净化器,小米,除甲醛", "brand_name": "小米", "category_name": "家电", "price": 1499.00, "stock": 80, "sales": 5600, "pic": ""},
    {"id": 43, "name": "追觅 H30 Ultra 洗地机", "sub_title": "60℃热水自清洁，LED屏显", "keywords": "家电,洗地机,追觅,清洁", "brand_name": "追觅", "category_name": "家电", "price": 3699.00, "stock": 20, "sales": 890, "pic": ""},
    {"id": 44, "name": "SK-II 神仙水 230ml", "sub_title": "PITERA精华，修护肌肤", "keywords": "护肤品,SK-II,精华水,修护,送礼", "brand_name": "SK-II", "category_name": "护肤品", "price": 1370.00, "stock": 60, "sales": 9800, "pic": ""},
    {"id": 45, "name": "海蓝之谜 修护精萃液 150ml", "sub_title": "深海焕颜，强韧肌肤屏障", "keywords": "护肤品,海蓝之谜,精华,修护,高端", "brand_name": "海蓝之谜", "category_name": "护肤品", "price": 1500.00, "stock": 25, "sales": 3400, "pic": ""},
    {"id": 46, "name": "雅诗兰黛 小棕瓶精华 50ml", "sub_title": "第七代，修护抗老", "keywords": "护肤品,雅诗兰黛,精华,抗老,送礼", "brand_name": "雅诗兰黛", "category_name": "护肤品", "price": 1050.00, "stock": 45, "sales": 6200, "pic": ""},
    {"id": 47, "name": "兰蔻 小黑瓶精华肌底液 50ml", "sub_title": "二裂酵母精粹，强韧肌底", "keywords": "护肤品,兰蔻,精华,肌底液,送礼", "brand_name": "兰蔻", "category_name": "护肤品", "price": 1100.00, "stock": 50, "sales": 5400, "pic": ""},
    {"id": 48, "name": "NIKE Air Jordan 1 Retro", "sub_title": "经典复古篮球鞋，多色可选", "keywords": "运动鞋,AJ,NIKE,篮球鞋,潮流", "brand_name": "NIKE", "category_name": "运动鞋", "price": 1299.00, "stock": 30, "sales": 8900, "pic": ""},
    {"id": 49, "name": "Adidas Ultraboost 23", "sub_title": "BOOST科技，极致脚感", "keywords": "运动鞋,Adidas,跑鞋,BOOST", "brand_name": "Adidas", "category_name": "运动鞋", "price": 999.00, "stock": 50, "sales": 4500, "pic": ""},
    {"id": 50, "name": "安踏 C37 4.0 跑鞋", "sub_title": "柔韧缓震，城市轻跑", "keywords": "运动鞋,安踏,跑鞋,国产", "brand_name": "安踏", "category_name": "运动鞋", "price": 399.00, "stock": 200, "sales": 12000, "pic": ""},
    {"id": 51, "name": "李宁 飞电3.0 Ultra", "sub_title": "碳板竞速跑鞋，全马PB利器", "keywords": "运动鞋,李宁,碳板,竞速,马拉松", "brand_name": "李宁", "category_name": "运动鞋", "price": 2099.00, "stock": 15, "sales": 1200, "pic": ""},
    {"id": 52, "name": "新百伦 990v6", "sub_title": "美产经典，复古慢跑", "keywords": "运动鞋,新百伦,复古,慢跑", "brand_name": "新百伦", "category_name": "运动鞋", "price": 1899.00, "stock": 10, "sales": 670, "pic": ""},
]


def search_products_in_memory(
    keyword: str = "",
    brand_id: int | None = None,
    category_id: int | None = None,
    page_num: int = 1,
    page_size: int = 5,
    sort: int = 0,
) -> dict:
    """Search products in local sample data using keyword matching."""
    results = SAMPLE_PRODUCTS[:]

    if keyword:
        kw = keyword.lower()
        results = [
            p for p in results
            if kw in p["name"].lower()
            or kw in (p.get("keywords", "")).lower()
            or kw in (p.get("sub_title", "")).lower()
            or kw in (p.get("brand_name", "")).lower()
            or kw in (p.get("category_name", "")).lower()
        ]

    if brand_id is not None:
        results = [p for p in results if p.get("brand_name") == brand_id] if isinstance(brand_id, str) else results

    if sort == 0:  # relevance: keyword matches in name first
        if keyword:
            kw = keyword.lower()
            results.sort(key=lambda p: (
                0 if kw in p["name"].lower() else 1
            ))
    elif sort == 1:  # newest → by id descending (proxy)
        results.sort(key=lambda p: p["id"], reverse=True)
    elif sort == 2:  # sales
        results.sort(key=lambda p: p.get("sales", 0), reverse=True)
    elif sort == 3:  # price asc
        results.sort(key=lambda p: p.get("price", 0))
    elif sort == 4:  # price desc
        results.sort(key=lambda p: p.get("price", 0), reverse=True)

    total = len(results)
    start = (page_num - 1) * page_size
    page = results[start:start + page_size]

    return {
        "success": True,
        "total": total,
        "products": page,
        "source": "sample_data",
    }


def recommend_by_product_id(product_id: int, page_size: int = 5) -> dict:
    """Recommend similar products by category/brand match."""
    target = None
    for p in SAMPLE_PRODUCTS:
        if p["id"] == product_id:
            target = p
            break
    if not target:
        return {"success": False, "error": "商品不存在", "products": [], "source": "sample_data"}

    scored = []
    for p in SAMPLE_PRODUCTS:
        if p["id"] == product_id:
            continue
        score = 0
        if p["category_name"] == target["category_name"]:
            score += 3
        if p["brand_name"] == target["brand_name"]:
            score += 2
        if target.get("keywords"):
            for kw in target["keywords"].split(","):
                if kw.strip() in (p.get("keywords") or ""):
                    score += 1
        if score > 0:
            scored.append((score, p))

    scored.sort(key=lambda x: x[0], reverse=True)
    products = [p for _, p in scored[:page_size]]

    return {
        "success": True,
        "total": len(products),
        "products": products,
        "source": "sample_data",
    }


def recommend_by_scene(scene: str, page_size: int = 5) -> dict:
    """Recommend products based on scene/theme keywords."""
    scene_lower = scene.lower()
    results = []
    for p in SAMPLE_PRODUCTS:
        kw = (p.get("name", "") + p.get("keywords", "") + p.get("sub_title", "") + p.get("category_name", "")).lower()
        if scene_lower in kw:
            results.append(p)
    if not results:
        results = sorted(SAMPLE_PRODUCTS, key=lambda p: p.get("sales", 0), reverse=True)
    return {
        "success": True,
        "total": min(len(results), page_size),
        "products": results[:page_size],
        "source": "sample_data",
    }


def get_hot_products(page_size: int = 10) -> dict:
    """Get top-selling products."""
    sorted_products = sorted(SAMPLE_PRODUCTS, key=lambda p: p.get("sales", 0), reverse=True)
    return {
        "success": True,
        "total": len(sorted_products[:page_size]),
        "products": sorted_products[:page_size],
        "source": "sample_data",
    }


def get_categories() -> list[str]:
    """Get all available category names."""
    cats = set()
    for p in SAMPLE_PRODUCTS:
        if p.get("category_name"):
            cats.add(p["category_name"])
    return sorted(cats)


def get_brands() -> list[str]:
    """Get all available brand names."""
    brands = set()
    for p in SAMPLE_PRODUCTS:
        if p.get("brand_name"):
            brands.add(p["brand_name"])
    return sorted(brands)
