import random

# ==========================================
# 1. 地圖資料設定 (共 24 格)
# 類型：start(起點), farm(農田), event(事件), jail(監獄), rest(休息站), goto_jail(前往監獄)
# ==========================================
BOARD = [
    {"name": "🚩 拓荒起點", "type": "start", "desc": "經過領取 $200 拓荒補助金"},
    {"name": "🌾 黃金小麥田", "type": "farm", "crop": "小麥", "price": 100, "base_rent": 20, "upgrade_cost": 50},
    {"name": "❓ 邊境事件", "type": "event"},
    {"name": "🌽 甜玉米農莊", "type": "farm", "crop": "玉米", "price": 120, "base_rent": 25, "upgrade_cost": 60},
    {"name": "🥔 紅土馬鈴薯田", "type": "farm", "crop": "馬鈴薯", "price": 140, "base_rent": 30, "upgrade_cost": 70},
    {"name": "⛺ 驛站休息區", "type": "rest", "desc": "免費休息一晚，恢復體力 (+$50 補給)"},
    {"name": "🌻 向日葵花田", "type": "farm", "crop": "向日葵", "price": 160, "base_rent": 35, "upgrade_cost": 80},
    {"name": "❓ 邊境事件", "type": "event"},
    {"name": "🎃 南瓜豐收園", "type": "farm", "crop": "南瓜", "price": 180, "base_rent": 40, "upgrade_cost": 90},
    {"name": "⛓️ 治安官監獄", "type": "jail", "desc": "探監路過，安全無虞"},
    {"name": "🍎 紅蘋果果園", "type": "farm", "crop": "蘋果", "price": 200, "base_rent": 45, "upgrade_cost": 100},
    {"name": "🍇 河谷葡萄園", "type": "farm", "crop": "葡萄", "price": 220, "base_rent": 50, "upgrade_cost": 110},
    {"name": "⛺ 溪畔休息站", "type": "rest", "desc": "在溪邊釣魚休憩 (+$50 補給)"},
    {"name": "🍓 草莓溫室農田", "type": "farm", "crop": "草莓", "price": 240, "base_rent": 55, "upgrade_cost": 120},
    {"name": "❓ 邊境事件", "type": "event"},
    {"name": "🌿 優質牧草地", "type": "farm", "crop": "牧草", "price": 260, "base_rent": 60, "upgrade_cost": 130},
    {"name": "🚔 違反水權法", "type": "goto_jail", "desc": "直接送往治安官監獄，暫停行動 1 回合！"},
    {"name": "🍑 蜜桃山谷園", "type": "farm", "crop": "蜜桃", "price": 280, "base_rent": 65, "upgrade_cost": 140},
    {"name": "❓ 邊境事件", "type": "event"},
    {"name": "🥜 花生種植園", "type": "farm", "crop": "花生", "price": 300, "base_rent": 70, "upgrade_cost": 150},
    {"name": "⛺ 峽谷休息站", "type": "rest", "desc": "欣賞峽谷夕陽 (+$50 補給)"},
    {"name": "☕ 高地咖啡莊園", "type": "farm", "crop": "咖啡豆", "price": 340, "base_rent": 85, "upgrade_cost": 170},
    {"name": "❓ 邊境事件", "type": "event"},
    {"name": "🍷 皇家葡萄酒莊", "type": "farm", "crop": "釀酒葡萄", "price": 400, "base_rent": 100, "upgrade_cost": 200},
]

# 農田設施等級名稱 (設施越多，過路費/農產品收益越高)
FACILITY_LEVELS = [
    "無設施 (荒地開墾)",
    "🏚️ 1級：木造穀倉 (收益 x2)",
    "💧 2級：風力灌溉水車 (收益 x3)",
    "🚜 3級：蒸汽自動化農機 (收益 x4)"
]

# 四種幸運骰子技能
SKILLS_INFO = {
    "1": {"name": "🟣 魔法紫", "turns": 3, "desc": "一顆骰子保證 6 點，另一顆隨機 (持續 3 回合)"},
    "2": {"name": "🔵 星空藍", "turns": 1, "desc": "必定擲出豹子，點數隨機 (持續 1 回合)"},
    "3": {"name": "🔴 勇氣紅", "turns": 1, "desc": "若對手贏得擲骰對決，抵銷該勝場且對手不前進 (持續 1 回合)"},
    "4": {"name": "🟡 幸運金", "turns": 3, "desc": "對手若擲出豹子，強制重擲直到不是豹子 (持續 3 回合)"}
}

# 狀態初始化
for tile in BOARD:
    if tile["type"] == "farm":
        tile["owner"] = None
        tile["level"] = 0  # 0 ~ 3 級設施

players = {
    "player": {
        "name": "🧑 玩家農場主",
        "pos": 0,
        "money": 1500,
        "laps": 0,
        "jail_turns": 0,
        "skills": {}
    },
    "computer": {
        "name": "🤖 電腦大地主",
        "pos": 0,
        "money": 1500,
        "laps": 0,
        "jail_turns": 0,
        "skills": {}
    }
}

GOAL_LAPS = 2       # 跑完 2 圈奪冠（或使對手破產直接獲勝）
BOARD_SIZE = len(BOARD)


def calculate_rent(tile):
    """根據農田設施等級計算過路費（設施越多繳越多）"""
    return tile["base_rent"] * (tile["level"] + 1)


def trigger_event(actor_key):
    """處理邊境事件卡"""
    actor = players[actor_key]
    events = [
        ("🌦️ 風調雨順，作物大豐收！獲得獎金 $150！", 150, 0),
        ("🦗 遭遇蝗蟲過境，緊急購買藥劑花費 $100！", -100, 0),
        ("🐎 借到一匹快馬，額外向前奔馳 3 步！", 0, 3),
        ("🚧 前方道路泥濘，被迫向後退 2 步！", 0, -2),
        ("🎁 發現拓荒者遺留的幸運寶箱！獲得隨機幸運技能！", 0, 0)
    ]
    desc, money_diff, step_diff = random.choice(events)
    print(f"   📜 事件觸發：{desc}")

    actor["money"] += money_diff
    if "幸運寶箱" in desc:
        skill_key = random.choice(["1", "2", "3", "4"])
        s = SKILLS_INFO[skill_key]
        actor["skills"][s["name"]] = actor["skills"].get(s["name"], 0) + s["turns"]
        print(f"   ✨ {actor['name']} 獲得了【{s['name']}】({s['turns']} 回合)！")

    if step_diff != 0:
        move_player(actor_key, step_diff, trigger_tile=False)


def handle_tile(actor_key):
    """處理踩到格子的互動邏輯"""
    actor = players[actor_key]
    opponent_key = "computer" if actor_key == "player" else "player"
    opponent = players[opponent_key]
    tile = BOARD[actor["pos"]]

    print(f"📍 {actor['name']} 抵達了第 {actor['pos']} 格：【{tile['name']}】")

    if tile["type"] == "start":
        print(f"   🚩 {tile['desc']}")

    elif tile["type"] == "rest":
        actor["money"] += 50
        print(f"   ⛺ {tile['desc']} (目前資金：${actor['money']})")

    elif tile["type"] == "jail":
        print(f"   ⛓️ {tile['desc']}")

    elif tile["type"] == "goto_jail":
        print(f"   🚔 {tile['desc']}")
        actor["pos"] = 9  # 傳送到第 9 格治安官監獄
        actor["jail_turns"] = 1

    elif tile["type"] == "event":
        trigger_event(actor_key)

    elif tile["type"] == "farm":
        # 情況 1：無主農田 -> 購買
        if tile["owner"] is None:
            print(f"   🌱 這是一塊無主的【{tile['crop']}】農田，售價 ${tile['price']}，基礎收益 ${tile['base_rent']}。")
            if actor_key == "player":
                if actor["money"] >= tile["price"]:
                    ans = input(f"   👉 是否購買這塊農田？(y/n，目前資金 ${actor['money']})：").strip().lower()
                    if ans == "y":
                        actor["money"] -= tile["price"]
                        tile["owner"] = "player"
                        print(f"   ✅ 購買成功！你成為【{tile['name']}】的農場主！(剩餘資金 ${actor['money']})")
                else:
                    print("   💸 資金不足，無法購買。")
            else:
                # 電腦 AI 購買決策
                if actor["money"] >= tile["price"] + 150:
                    actor["money"] -= tile["price"]
                    tile["owner"] = "computer"
                    print(f"   🤖 電腦買下了【{tile['name']}】！(電腦剩餘資金 ${actor['money']})")

        # 情況 2：自己的農田 -> 升級農業設施
        elif tile["owner"] == actor_key:
            lvl = tile["level"]
            print(f"   🏡 回到自家農田！目前設施：【{FACILITY_LEVELS[lvl]}】")
            if lvl < 3:
                cost = tile["upgrade_cost"]
                next_rent = tile["base_rent"] * (lvl + 2)
                if actor_key == "player":
                    if actor["money"] >= cost:
                        ans = input(f"   👉 是否花費 ${cost} 建造【{FACILITY_LEVELS[lvl + 1]}】？(收益將升至 ${next_rent}) (y/n)：").strip().lower()
                        if ans == "y":
                            actor["money"] -= cost
                            tile["level"] += 1
                            print(f"   🔨 建造完成！目前為【{FACILITY_LEVELS[tile['level']]}】！")
                else:
                    if actor["money"] >= cost + 200:
                        actor["money"] -= cost
                        tile["level"] += 1
                        print(f"   🤖 電腦升級了農田設施，目前為【{FACILITY_LEVELS[tile['level']]}】！")
            else:
                print("   🌟 該農田設施已達最高等級！")

        # 情況 3：對手的農田 -> 支付農產品採購費（過路費）
        else:
            rent = calculate_rent(tile)
            print(f"   💰 這是 {opponent['name']} 的農田（{FACILITY_LEVELS[tile['level']]}）！")
            print(f"   💸 {actor['name']} 必須支付 ${rent} 過路費給 {opponent['name']}！")
            actor["money"] -= rent
            opponent["money"] += rent
            print(f"   📊 交易後資金 ➔ 玩家：${players['player']['money']} | 電腦：${players['computer']['money']}")


def move_player(actor_key, steps, trigger_tile=True):
    """移動角色並計算圈數"""
    actor = players[actor_key]
    old_pos = actor["pos"]
    new_pos = old_pos + steps

    if new_pos >= BOARD_SIZE:
        actor["laps"] += new_pos // BOARD_SIZE
        actor["money"] += 200
        print(f"   🎊 {actor['name']} 經過起點，領取 $200 補助金！目前完成 {actor['laps']}/{GOAL_LAPS} 圈！")

    actor["pos"] = max(0, new_pos % BOARD_SIZE)

    if trigger_tile and actor["laps"] < GOAL_LAPS:
        handle_tile(actor_key)


def roll_dice_for(actor_key, opponent_key):
    """執行雙骰投擲並套用幸運技能"""
    actor = players[actor_key]
    opponent = players[opponent_key]

    # 檢查星空藍 / 魔法紫
    if actor["skills"].get("🔵 星空藍", 0) > 0:
        d1 = random.randint(1, 6)
        d2 = d1
        print(f"   🔵 {actor['name']} 觸發【星空藍】：必定擲出豹子！")
    elif actor["skills"].get("🟣 魔法紫", 0) > 0:
        d1 = 6
        d2 = random.randint(1, 6)
        print(f"   🟣 {actor['name']} 觸發【魔法紫】：第一顆骰子保證 6 點！")
    else:
        d1 = random.randint(1, 6)
        d2 = random.randint(1, 6)

    # 檢查對手的幸運金（若自己擲出豹子，被對手強制重擲）
    if opponent["skills"].get("🟡 幸運金", 0) > 0:
        rerolls = 0
        while d1 == d2:
            rerolls += 1
            d1 = random.randint(1, 6)
            d2 = random.randint(1, 6)
        if rerolls > 0:
            print(f"   🟡 {opponent['name']} 的【幸運金】生效！{actor['name']} 的豹子被強制重擲了 {rerolls} 次！")

    return d1, d2


# ==========================================
# 2. 遊戲主流程
# ==========================================
print("=" * 55)
print("🌾 歡迎來到【19 世紀西部拓荒：大農場主】24 格大富翁 🌾")
print("遊戲規則：")
print("1. 每回合雙方各擲兩顆骰子，「豹子通殺」一般組合，否則比總點數。")
print("2. 單局贏家依擲出總點數前進，可購買農田並建造穀倉/水車/農機提升收益。")
print(f"3. 率先跑完 {GOAL_LAPS} 圈，或使對手資金破產（< $0）即獲得最終勝利！")
print("=" * 55)

print("\n請選擇你的開局幸運骰子技能：")
for k, v in SKILLS_INFO.items():
    print(f"  [{k}] {v['name']}：{v['desc']}")

choice = input("👉 請輸入技能編號 (1~4，預設為 1)：").strip()
if choice not in SKILLS_INFO:
    choice = "1"
chosen = SKILLS_INFO[choice]
players["player"]["skills"][chosen["name"]] = chosen["turns"]
print(f"\n✅ 你裝備了【{chosen['name']}】！拓荒之旅正式開始！\n")

round_num = 1
while (
    players["player"]["laps"] < GOAL_LAPS
    and players["computer"]["laps"] < GOAL_LAPS
    and players["player"]["money"] >= 0
    and players["computer"]["money"] >= 0
):
    print("=" * 55)
    print(f"🔄 第 {round_num} 回合")
    p_buffs = [f"{k}(剩{v}回合)" for k, v in players["player"]["skills"].items() if v > 0]
    print(f"✨ 玩家生效技能：{', '.join(p_buffs) if p_buffs else '無'}")
    print(f"💰 資金狀態 ➔ 玩家：${players['player']['money']} (第 {players['player']['laps']+1} 圈, 第 {players['player']['pos']} 格) | "
          f"電腦：${players['computer']['money']} (第 {players['computer']['laps']+1} 圈, 第 {players['computer']['pos']} 格)")

    input("👉 按 Enter 鍵進行本回合雙骰對決...")

    # 雙骰投擲
    p_d1, p_d2 = roll_dice_for("player", "computer")
    c_d1, c_d2 = roll_dice_for("computer", "player")

    p_total, p_pair = p_d1 + p_d2, (p_d1 == p_d2)
    c_total, c_pair = c_d1 + c_d2, (c_d1 == c_d2)

    print(f"🧑 玩家擲出：[{p_d1}] [{p_d2}] (總和 {p_total}) {'🔥豹子！' if p_pair else ''}")
    print(f"🤖 電腦擲出：[{c_d1}] [{c_d2}] (總和 {c_total}) {'🔥豹子！' if c_pair else ''}")

    # 勝負判定
    winner = "tie"
    if p_pair and not c_pair:
        winner = "player"
    elif c_pair and not p_pair:
        winner = "computer"
    else:
        if p_total > c_total:
            winner = "player"
        elif c_total > p_total:
            winner = "computer"

    # 移動與監獄狀態處理
    if winner == "player":
        if players["player"]["jail_turns"] > 0:
            print("⛓️ 玩家本回合正在監獄反省中，扣除 1 回合刑期，原地不動！")
            players["player"]["jail_turns"] -= 1
        else:
            print(f"🎉 玩家贏得對決！前進 {p_total} 步！")
            move_player("player", p_total)

    elif winner == "computer":
        if players["player"]["skills"].get("🔴 勇氣紅", 0) > 0:
            print("🛡️ 玩家觸發【勇氣紅】：成功抵銷電腦勝場！電腦本回合不前進！")
        elif players["computer"]["jail_turns"] > 0:
            print("⛓️ 電腦本回合正在監獄反省中，扣除 1 回合刑期，原地不動！")
            players["computer"]["jail_turns"] -= 1
        else:
            print(f"💀 電腦贏得對決！電腦前進 {c_total} 步！")
            move_player("computer", c_total)
    else:
        print("🤝 雙方點數完全平手，原地不動！")

    # 扣除本回合技能持續次數
    for who in ["player", "computer"]:
        for s_name in list(players[who]["skills"].keys()):
            if players[who]["skills"][s_name] > 0:
                players[who]["skills"][s_name] -= 1

    round_num += 1

# ==========================================
# 3. 最終結算畫面
# ==========================================
print("\n" + "=" * 55)
print("🏁 遊戲結束！最終結算報告 🏁")
if players["player"]["money"] < 0:
    print("💔 玩家資金破產，電腦大地主獲得勝利！")
elif players["computer"]["money"] < 0:
    print("🏆 電腦資金破產，恭喜玩家成為西部最強大農場主！")
elif players["player"]["laps"] >= GOAL_LAPS:
    print("🏆 恭喜玩家率先跑完兩圈，奪得拓荒大富翁總冠軍！")
else:
    print("💔 電腦率先跑完兩圈奪冠，下次再來挑戰！")
print(f"最終資金 ➔ 玩家：${players['player']['money']} | 電腦：${players['computer']['money']}")
print("=" * 55)