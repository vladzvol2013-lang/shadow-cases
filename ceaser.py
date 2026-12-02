import tkinter as tk
import random
import json
import os
import threading

try:
    import winsound
except ImportError:
    winsound = None

sound_enabled = True


def play_sound(sound_type):
    if not sound_enabled or winsound is None:
        return

    def _worker():
        try:
            if sound_type == "tick":
                # Короткий щелчок карточки в рулетке или колесе
                winsound.Beep(950, 18)
            elif sound_type == "click":
                # Мягкий клик кнопки
                winsound.Beep(650, 30)
            elif sound_type == "win":
                # Победа (обычный дроп / апгрейд)
                winsound.Beep(523, 80)
                winsound.Beep(659, 80)
                winsound.Beep(784, 140)
            elif sound_type == "legendary":
                # Джекпот (Легендарный скин или x3)
                winsound.Beep(523, 70)
                winsound.Beep(659, 70)
                winsound.Beep(784, 70)
                winsound.Beep(1046, 220)
            elif sound_type == "lose":
                # Проигрыш в апгрейде
                winsound.Beep(320, 120)
                winsound.Beep(220, 220)
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "users_db.json")
users_db = {}
current_user = None

balance = 1500
inventory = []
used_promos = []


def load_db():
    global users_db
    if not os.path.exists(SAVE_FILE):
        users_db = {}
        return
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            users_db = data if isinstance(data, dict) else {}
    except Exception as e:
        print("Ошибка загрузки базы:", e)
        users_db = {}


def save_game():
    if current_user is None or current_user not in users_db:
        return
    users_db[current_user]["balance"] = balance
    users_db[current_user]["inventory"] = [list(item) for item in inventory]
    users_db[current_user]["used_promos"] = list(used_promos)

    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump(users_db, file, ensure_ascii=False, indent=4)
    except Exception as e:
        print("Ошибка сохранения базы:", e)


load_db()


opening = False
selected_case = "Базовый"

inventory_window = None
inventory_list = None
inventory_count = None
selected_info = None
upgrade_window = None






cases = {
    "Базовый": {
        "price": 200,
        "icon": "📦",
        "skins": [
            ("MP7 | Army Recon", "Обычный", 15, 22),
            ("MAG-7 | Rust Coat", "Обычный", 25, 20),
            ("PP-Bizon | Sand Dashed", "Обычный", 35, 18),
            ("P250 | Sand", "Обычный", 50, 14),
            ("Five-SeveN | Forest", "Обычный", 60, 10),
            ("Glock-18 | Blue", "Обычный", 80, 6),
            ("MP9 | Dart", "Необычный", 130, 4),
            ("AK-47 | Green", "Необычный", 180, 3),
            ("M4A1-S | Nitro", "Редкий", 350, 1.5),
            ("AWP | Redline", "Редкий", 600, 1),
            ("M4A4 | Dragon", "Эпический", 1500, 0.4),
            ("Karambit | Gold", "Легендарный", 10000, 0.1)
        ]
    },

    "Премиум": {
        "price": 500,
        "icon": "🎁",
        "skins": [
            ("USP-S | Forest", "Обычный", 120, 20),
            ("CZ75 | Victoria", "Обычный", 180, 16),
            ("P90 | Asiimov", "Необычный", 280, 18),
            ("AK-47 | Blue", "Необычный", 350, 15),
            ("Desert Eagle | Code Red", "Редкий", 550, 11),
            ("AWP | Redline", "Редкий", 800, 9),
            ("M4A4 | Dragon", "Эпический", 2200, 6),
            ("Bayonet | Doppler", "Легендарный", 8500, 3),
            ("Karambit | Gold", "Легендарный", 13000, 2)
        ]
    },
    "Элитный": {
        "price": 1000,
        "icon": "💎",
        "skins": [
            ("Glock-18 | Fade", "Необычный", 500, 18),
            ("AK-47 | Fire", "Необычный", 650, 16),
            ("M4A1-S | Printstream", "Редкий", 1100, 15),
            ("AWP | Asiimov", "Редкий", 1800, 14),
            ("AK-47 | Bloodsport", "Эпический", 2600, 12),
            ("M4A4 | Emperor", "Эпический", 3500, 10),
            ("Desert Eagle | Printstream ST", "Эпический", 5200, 7),
            ("Navaja Knife | Doppler", "Легендарный", 8500, 4),
            ("Talon Knife | Marble", "Легендарный", 14000, 2.5),
            ("Butterfly | Ruby", "Легендарный", 22000, 1.5)
        ]
    },

    "Мифический": {
        "price": 10000,
        "icon": "👑",
        "skins": [
            ("Desert Eagle | Blaze", "Редкий", 6000, 22),
            ("M4A1-S | Hot Rod", "Редкий", 8500, 18),
            ("AK-47 | Wild Lotus", "Эпический", 13000, 17),
            ("M4A4 | Howl", "Эпический", 18000, 15),
            ("AWP | Dragon Lore", "Эпический", 28000, 12),
            ("AWP | Gungnir", "Легендарный", 45000, 8),
            ("M9 Bayonet | Emerald", "Легендарный", 65000, 5),
            ("Karambit | Blue Gem", "Легендарный", 150000, 3)
        ]
    },
    "Титан": {
        "price": 50000,
        "icon": "🔥",
        "skins": [
            ("AK-47 | Gold Arabesque", "Эпический", 32000, 26),
            ("AWP | Medusa", "Эпический", 42000, 22),
            ("Gloves | Pandora Box", "Эпический", 58000, 18),
            ("Butterfly | Sapphire", "Легендарный", 95000, 14),
            ("M9 Bayonet | Ruby", "Легендарный", 140000, 10),
            ("Skeleton | Fade", "Легендарный", 220000, 6),
            ("Karambit | Case Hardened 387", "Легендарный", 450000, 4)
        ]
    },
    "Олимп": {
        "price": 100000,
        "icon": "⚡",
        "skins": [
            ("Gloves | Hedge Maze", "Эпический", 65000, 25),
            ("AWP | Dragon Lore Souvenir", "Эпический", 90000, 22),
            ("Butterfly | Emerald", "Легендарный", 160000, 18),
            ("M9 Bayonet | Crimson Web FN", "Легендарный", 250000, 15),
            ("Karambit | Starlight", "Легендарный", 400000, 10),
            ("AK-47 | Blue Gem 661 ST", "Легендарный", 750000, 7),
            ("Shadow Dagger | Admin", "Легендарный", 1500000, 3)
        ]
    },
    "Олимп": {
        "price": 100000,
        "icon": "⚡",
        "skins": [
            ("Gloves | Hedge Maze", "Эпический", 65000, 25),
            ("AWP | Dragon Lore Souvenir", "Эпический", 90000, 22),
            ("Butterfly | Emerald", "Легендарный", 160000, 18),
            ("M9 Bayonet | Crimson Web FN", "Легендарный", 250000, 15),
            ("Karambit | Starlight", "Легендарный", 400000, 10),
            ("AK-47 | Blue Gem 661 ST", "Легендарный", 750000, 7),
            ("Shadow Dagger | Admin", "Легендарный", 1500000, 3)
        ]
    },
    "Вселенная": {
        "price": 1000000,
        "icon": "🌌",
        "skins": [
            ("Gloves | Vice FN", "Эпический", 650000, 28.5),
            ("AWP | Gungnir Souvenir", "Эпический", 900000, 24),
            ("Karambit | Sapphire FN", "Легендарный", 1600000, 19),
            ("Butterfly | Crimson Web ST", "Легендарный", 2800000, 14),
            ("M9 Bayonet | Blue Gem 601", "Легендарный", 4500000, 9),
            ("AK-47 | Case Hardened 661 Titan Holo", "Легендарный", 7500000, 5),
            ("Sticker | Titan (Holo) 2014", "Легендарный", 10000000, 0.5)
        ]
    }
}
rarity_colors = {
    "Обычный": "#aaaaaa",
    "Необычный": "#38bdf8",
    "Редкий": "#8b5cf6",
    "Эпический": "#ec4899",
    "Легендарный": "#f5c542"
}

root = tk.Tk()
root.title("SHADOW CASES")
root.geometry("850x850")
root.minsize(750, 780)
root.resizable(True, True)
root.configure(bg="#171923")

# Нижняя панель создаётся и резервирует место СРАЗУ,
# до размещения остальных элементов главного окна.
bottom_frame = tk.Frame(root, bg="#171923")
bottom_frame.pack(side="bottom", fill="x", pady=(8, 14))
user_label = tk.Label(
    root,
    text="👤 Игрок: Гость",
    font=("Arial", 11, "bold"),
    fg="#aaaaaa",
    bg="#171923"
)
user_label.pack(pady=(8, 0))


def start_user_session(username):
    global current_user, balance, inventory, used_promos
    current_user = username
    data = users_db[username]

    balance = int(data.get("balance", 1500))
    inventory = data.get("inventory", [])
    used_promos = data.get("used_promos", [])

    user_label.config(text=f"👤 Игрок: {username}", fg="#38bdf8")
    update_balance()
    update_inventory()


def show_auth_window():
    load_db()
    root.withdraw()  # Скрываем главное окно игры до входа

    auth_win = tk.Toplevel(root)
    auth_win.title("SHADOW CASES — Вход и регистрация")
    auth_win.geometry("420x380")
    auth_win.resizable(False, False)
    auth_win.configure(bg="#171923")

    # Если закрыть окно входа крестиком — закрывается вся программа
    auth_win.protocol("WM_DELETE_WINDOW", root.destroy)

    tk.Label(
        auth_win,
        text="SHADOW CASES",
        font=("Arial", 24, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=15)

    tk.Label(
        auth_win,
        text="Логин:",
        font=("Arial", 12, "bold"),
        fg="white",
        bg="#171923"
    ).pack()

    login_entry = tk.Entry(
        auth_win,
        font=("Arial", 13),
        width=22,
        justify="center",
        bg="#252a3a",
        fg="white",
        insertbackground="white"
    )
    login_entry.pack(pady=5)
    login_entry.focus()

    tk.Label(
        auth_win,
        text="Пароль:",
        font=("Arial", 12, "bold"),
        fg="white",
        bg="#171923"
    ).pack(pady=(8, 0))

    pass_entry = tk.Entry(
        auth_win,
        font=("Arial", 13),
        width=22,
        justify="center",
        show="*",
        bg="#252a3a",
        fg="white",
        insertbackground="white"
    )
    pass_entry.pack(pady=5)

    auth_status = tk.Label(
        auth_win,
        text="Войди или создай новый аккаунт",
        font=("Arial", 10, "bold"),
        fg="#aaaaaa",
        bg="#171923"
    )
    auth_status.pack(pady=10)

    def do_login():
        load_db()
        username = login_entry.get().strip().lower()
        password = pass_entry.get().strip()

        if not username or not password:
            auth_status.config(text="Заполни логин и пароль!", fg="#ff5555")
            return

        if username not in users_db:
            auth_status.config(text="Аккаунт не найден!", fg="#ff5555")
            return

        if users_db[username]["password"] != password:
            auth_status.config(text="Неверный пароль!", fg="#ff5555")
            return

        start_user_session(username)
        auth_win.destroy()
        root.deiconify()

    def do_register():
        load_db()
        username = login_entry.get().strip().lower()
        password = pass_entry.get().strip()

        if len(username) < 3 or len(password) < 3:
            auth_status.config(text="Логин и пароль от 3 символов!", fg="#ff5555")
            return

        if username in users_db:
            auth_status.config(text="Этот логин уже занят!", fg="#ff5555")
            return

        users_db[username] = {
            "password": password,
            "balance": 1500,
            "inventory": [],
            "used_promos": []
        }
        start_user_session(username)
        save_game()

        auth_win.destroy()
        root.deiconify()

    btns = tk.Frame(auth_win, bg="#171923")
    btns.pack(pady=10)

    tk.Button(
        btns,
        text="ВОЙТИ",
        font=("Arial", 12, "bold"),
        bg="#55bb77",
        fg="black",
        width=14,
        height=2,
        command=do_login
    ).pack(side="left", padx=8)

    tk.Button(
        btns,
        text="РЕГИСТРАЦИЯ",
        font=("Arial", 12, "bold"),
        bg="#eab308",
        fg="black",
        width=14,
        height=2,
        command=do_register
    ).pack(side="left", padx=8)

tk.Label(
    root,
    text="SHADOW CASES",
    font=("Arial", 30, "bold"),
    fg="#f5c542",
    bg="#171923"
).pack(pady=15)

balance_label = tk.Label(
    root,
    font=("Arial", 18, "bold"),
    fg="#55e68a",
    bg="#171923"
)
balance_label.pack()


def update_balance():
    balance_label.config(text=f"💰 БАЛАНС: {balance} монет")


tk.Label(
    root,
    text="МАГАЗИН КЕЙСОВ",
    font=("Arial", 16, "bold"),
    fg="white",
    bg="#171923"
).pack(pady=12)

shop = tk.Frame(root, bg="#171923")
shop.pack()

case_buttons = {}


def choose_case(name):
    global selected_case
    selected_case = name
    case_info.config(
        text=f"{cases[name]['icon']} {name} кейс\n"
             f"Цена: {cases[name]['price']} монет"
    )
    for n, b in case_buttons.items():
        b.config(
            bg="#eab308" if n == name else "#303746",
            fg="black" if n == name else "white"
        )


for name in cases:
    b = tk.Button(
        shop,
        text=f"{cases[name]['icon']}\n{name}\n"
             f"{cases[name]['price']} м.",
        font=("Arial", 10, "bold"),
        width=11,
        height=3,
        bg="#303746",
        fg="white",
        command=lambda n=name: choose_case(n)
    )
    b.pack(side="left", padx=4)
    case_buttons[name] = b


case_info = tk.Label(
    root,
    text="",
    font=("Arial", 15, "bold"),
    fg="white",
    bg="#252a3a",
    width=45,
    height=2
)
case_info.pack(pady=12)

roulette_canvas = tk.Canvas(
    root,
    width=650,
    height=110,
    bg="#252a3a",
    highlightthickness=2,
    highlightbackground="#303746"
)
roulette_canvas.pack(pady=8)

result_label = tk.Label(
    root,
    text="ВЫБЕРИ КЕЙС!",
    font=("Arial", 15, "bold"),
    fg="white",
    bg="#171923"
)
result_label.pack(pady=5)


def update_inventory():
    if inventory_window is None or not inventory_window.winfo_exists():
        return
    inventory_list.delete(0, tk.END)
    for item in inventory:
        inventory_list.insert(
            tk.END,
            f"{item[0]} | {item[1]} | {item[2]} монет"
        )
    inventory_count.config(text=f"Предметов в инвентаре: {len(inventory)}")


def close_inventory():
    global inventory_window, inventory_list, inventory_count, selected_info
    inventory_window.destroy()
    inventory_window = None
    inventory_list = None
    inventory_count = None
    selected_info = None


def open_inventory():
    global inventory_window, inventory_list, inventory_count, selected_info

    if inventory_window is not None and inventory_window.winfo_exists():
        inventory_window.lift()
        return

    inventory_window = tk.Toplevel(root)
    inventory_window.title("МОЙ ИНВЕНТАРЬ")
    inventory_window.geometry("650x500")
    inventory_window.resizable(False, False)
    inventory_window.configure(bg="#171923")
    inventory_window.protocol("WM_DELETE_WINDOW", close_inventory)

    tk.Label(
        inventory_window,
        text="🎒 МОЙ ИНВЕНТАРЬ",
        font=("Arial", 24, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=15)

    inventory_count = tk.Label(
        inventory_window,
        text="",
        font=("Arial", 12),
        fg="#aaaaaa",
        bg="#171923"
    )
    inventory_count.pack(pady=5)

    inventory_list = tk.Listbox(
        inventory_window,
        width=70,
        height=13,
        bg="#252a3a",
        fg="white",
        font=("Arial", 11),
        borderwidth=0,
        selectbackground="#5555aa"
    )
    inventory_list.pack(pady=10)
    inventory_list.bind("<<ListboxSelect>>", show_selected)

    selected_info = tk.Label(
        inventory_window,
        text="Выбери предмет в инвентаре",
        font=("Arial", 11, "bold"),
        fg="white",
        bg="#171923"
    )
    selected_info.pack(pady=8)

    buttons_frame = tk.Frame(inventory_window, bg="#171923")
    buttons_frame.pack(pady=10)

    tk.Button(
        buttons_frame,
        text="ПРОДАТЬ СКИН",
        font=("Arial", 12, "bold"),
        bg="#55bb77",
        fg="black",
        width=18,
        command=sell_skin
    ).pack(side="left", padx=8)

    tk.Button(
        buttons_frame,
        text="ПРОДАТЬ ВСЁ",
        font=("Arial", 12, "bold"),
        bg="#bb5555",
        fg="white",
        width=18,
        command=sell_all
    ).pack(side="left", padx=8)

    update_inventory()


def show_selected(event=None):
    selection = inventory_list.curselection()
    if not selection:
        selected_info.config(text="Выбери предмет в инвентаре")
        return

    item = inventory[selection[0]]
    sell_price = int(item[2] * 0.9)
    selected_info.config(
        text=f"{item[0]} | {item[1]}\n"
             f"Цена: {item[2]} монет | Продажа: {sell_price} монет",
        fg=rarity_colors[item[1]]
    )


def sell_skin():
    global balance
    selection = inventory_list.curselection()
    if not selection:
        selected_info.config(text="СНАЧАЛА ВЫБЕРИ СКИН!", fg="#ff5555")
        return

    index = selection[0]
    item = inventory[index]
    sell_price = int(item[2] * 0.9)

    balance += sell_price
    inventory.pop(index)

    save_game()
    update_balance()
    update_inventory()

    selected_info.config(
        text=f"ПРОДАНО: {item[0]} (+{sell_price} монет)",
        fg="#55e68a"
    )


def sell_all():
    global balance
    if not inventory:
        selected_info.config(text="ИНВЕНТАРЬ ПУСТ!", fg="#ff5555")
        return

    total = sum(int(item[2] * 0.9) for item in inventory)
    balance += total
    inventory.clear()

    save_game()
    update_balance()
    update_inventory()

    selected_info.config(
        text=f"ВСЕ СКИНЫ ПРОДАНЫ! +{total} монет",
        fg="#55e68a"
    )


def open_upgrades():
    global upgrade_window
    if upgrade_window is not None and upgrade_window.winfo_exists():
        upgrade_window.lift()
        return

    upgrade_window = tk.Toplevel(root)
    upgrade_window.title("АПГРЕЙД СКИНОВ")
    upgrade_window.geometry("760x730")
    upgrade_window.resizable(False, False)
    upgrade_window.configure(bg="#171923")

    tk.Label(
        upgrade_window,
        text="⚡ АПГРЕЙД СКИНОВ",
        font=("Arial", 22, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=(10, 5))

    all_skins = {}
    for c in cases.values():
        for s in c["skins"]:
            skin_name = s[0]
            skin_price = s[2]
            if skin_name not in all_skins or skin_price > all_skins[skin_name][2]:
                all_skins[skin_name] = list(s)

    sorted_skins = sorted(all_skins.values(), key=lambda x: x[2])

    MYSTERY_ITEM = ["❓ СЕКРЕТНЫЙ x3", "Легендарный", 0, 12]
    target_skins = [MYSTERY_ITEM] + sorted_skins

    lists_frame = tk.Frame(upgrade_window, bg="#171923")
    lists_frame.pack(pady=5)

    left_frame = tk.Frame(lists_frame, bg="#171923")
    left_frame.pack(side="left", padx=15)

    tk.Label(
        left_frame,
        text="Твой скин:",
        font=("Arial", 12, "bold"),
        fg="white",
        bg="#171923"
    ).pack()

    source_list = tk.Listbox(
        left_frame,
        width=35,
        height=8,
        bg="#252a3a",
        fg="white",
        font=("Arial", 10),
        borderwidth=0,
        selectbackground="#5555aa",
        exportselection=False
    )
    source_list.pack(pady=4)

    right_frame = tk.Frame(lists_frame, bg="#171923")
    right_frame.pack(side="left", padx=15)

    tk.Label(
        right_frame,
        text="Желаемый скин:",
        font=("Arial", 12, "bold"),
        fg="white",
        bg="#171923"
    ).pack()

    target_list = tk.Listbox(
        right_frame,
        width=35,
        height=8,
        bg="#252a3a",
        fg="white",
        font=("Arial", 10),
        borderwidth=0,
        selectbackground="#5555aa",
        exportselection=False
    )
    target_list.pack(pady=4)

    for item in inventory:
        source_list.insert(tk.END, f"{item[0]} ({item[2]} монет)")

    for i, item in enumerate(target_skins):
        if i == 0:
            target_list.insert(tk.END, "❓ СЕКРЕТНЫЙ МНОЖИТЕЛЬ (x3)")
            target_list.itemconfig(0, fg="#f5c542")
        else:
            target_list.insert(tk.END, f"{item[0]} ({item[2]} монет)")

    coins_frame = tk.Frame(upgrade_window, bg="#171923")
    coins_frame.pack(pady=6)

    tk.Label(
        coins_frame,
        text="Добавить монет для шанса:",
        font=("Arial", 11, "bold"),
        fg="white",
        bg="#171923"
    ).pack(side="left", padx=5)

    coins_entry = tk.Entry(
        coins_frame,
        font=("Arial", 12),
        width=10,
        bg="#252a3a",
        fg="white",
        insertbackground="white"
    )
    coins_entry.insert(0, "0")
    coins_entry.pack(side="left", padx=5)

    # --- КРУТИЛКА (КОЛЕСО ШАНСА) ---
    import math

    wheel_canvas = tk.Canvas(
        upgrade_window,
        width=220,
        height=220,
        bg="#171923",
        highlightthickness=0
    )
    wheel_canvas.pack(pady=5)

    wheel_state = {
        "spinning": False,
        "angle": 0.0,
        "speed": 0.0,
        "chance": 0.0,
        "is_mystery": False,
        "last_sector": -1
    }


    def draw_upgrade_wheel(chance=0.0, pointer_angle=0.0, is_mystery=False):
        wheel_canvas.delete("all")
        cx, cy = 110, 110
        r_outer = 90
        r_inner = 58

        # Фоновый круг (зона проигрыша)
        wheel_canvas.create_oval(
            cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer,
            fill="#252a3a", outline="#384152", width=3
        )

        # Сектор победы (начинается сверху, с 12 часов = 90 градусов в tkinter, идёт по часовой = отрицательный extent)
        if chance > 0:
            win_extent = -(chance / 100.0) * 360.0
            sector_color = "#f5c542" if is_mystery else "#55e68a"
            wheel_canvas.create_arc(
                cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer,
                start=90, extent=win_extent,
                fill=sector_color, outline=""
            )

        # Внутренний круг (делаем кольцо как в настоящих апгрейдерах)
        wheel_canvas.create_oval(
            cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner,
            fill="#171923", outline="#384152", width=3
        )

        # Текст процентов в центре кольца
        pct_text = f"{chance:.1f}%" if chance > 0 else "—"
        pct_color = "#f5c542" if is_mystery else ("#55e68a" if chance > 0 else "#aaaaaa")
        wheel_canvas.create_text(
            cx, cy - 6,
            text=pct_text,
            fill=pct_color,
            font=("Arial", 16, "bold")
        )
        wheel_canvas.create_text(
            cx, cy + 16,
            text="ШАНС",
            fill="#aaaaaa",
            font=("Arial", 8, "bold")
        )

        # Стрелка-указатель (0° = верх, по часовой стрелке)
        rad = math.radians(pointer_angle - 90)
        tip_x = cx + (r_outer + 8) * math.cos(rad)
        tip_y = cy + (r_outer + 8) * math.sin(rad)

        base_r = r_inner + 4
        left_rad = math.radians(pointer_angle - 90 - 10)
        right_rad = math.radians(pointer_angle - 90 + 10)
        bx1 = cx + base_r * math.cos(left_rad)
        by1 = cy + base_r * math.sin(left_rad)
        bx2 = cx + base_r * math.cos(right_rad)
        by2 = cy + base_r * math.sin(right_rad)

        wheel_canvas.create_polygon(
            tip_x, tip_y, bx1, by1, bx2, by2,
            fill="#ff5555", outline="white", width=1
        )

    draw_upgrade_wheel(0.0, 0.0)

    message_label = tk.Label(
        upgrade_window,
        text="Выбери скины, чтобы увидеть сектор победы!",
        font=("Arial", 11, "bold"),
        fg="#38bdf8",
        bg="#171923"
    )
    message_label.pack(pady=4)

    def calculate_chance(event=None):
        if wheel_state["spinning"]:
            return None

        source_selection = source_list.curselection()
        target_selection = target_list.curselection()

        if not source_selection or not target_selection:
            draw_upgrade_wheel(0.0, 0.0)
            message_label.config(text="Сначала выбери оба скина!", fg="#ff5555")
            return None

        source = inventory[source_selection[0]]
        target = target_skins[target_selection[0]]

        if target[0] == "❓ СЕКРЕТНЫЙ x3":
            chance = 12.0
            wheel_state["chance"] = chance
            wheel_state["is_mystery"] = True
            draw_upgrade_wheel(chance, 0.0, is_mystery=True)
            message_label.config(
                text=f"❓ Шанс на x3 ({source[2] * 3} м.): {chance:.1f}%",
                fg="#f5c542"
            )
            return chance

        try:
            extra_coins = int(coins_entry.get())
            if extra_coins < 0:
                raise ValueError
        except ValueError:
            draw_upgrade_wheel(0.0, 0.0)
            message_label.config(text="Введи корректное число монет!", fg="#ff5555")
            return None

        if target[2] <= source[2]:
            draw_upgrade_wheel(0.0, 0.0)
            message_label.config(text="Выбери скин дороже своего!", fg="#ff5555")
            return None

        if extra_coins > balance:
            draw_upgrade_wheel(0.0, 0.0)
            message_label.config(text="Недостаточно монет на балансе!", fg="#ff5555")
            return None

        chance = min(90.0, (source[2] + extra_coins) / target[2] * 75)
        wheel_state["chance"] = chance
        wheel_state["is_mystery"] = False
        draw_upgrade_wheel(chance, 0.0, is_mystery=False)
        message_label.config(text=f"Шанс успеха: {chance:.1f}%", fg="#55e68a")
        return chance

    # Автоматически перерисовываем колесо при клике на любой список или вводе монет
    source_list.bind("<<ListboxSelect>>", calculate_chance)
    target_list.bind("<<ListboxSelect>>", calculate_chance)
    coins_entry.bind("<KeyRelease>", calculate_chance)

    def do_upgrade():
        global balance

        if wheel_state["spinning"]:
            return

        chance = calculate_chance()
        if chance is None:
            return

        source_index = source_list.curselection()[0]
        source_item = list(inventory[source_index])
        target = list(target_skins[target_list.curselection()[0]])
        is_mystery = (target[0] == "❓ СЕКРЕТНЫЙ x3")

        if not is_mystery:
            extra_coins = int(coins_entry.get())
            balance -= extra_coins

        inventory.pop(source_index)
        save_game()
        update_balance()
        update_inventory()

        source_list.delete(0, tk.END)
        for item in inventory:
            source_list.insert(tk.END, f"{item[0]} ({item[2]} монет)")

        # Определяем исход заранее и подбираем итоговый угол остановки стрелки
        is_win = (random.random() * 100 < chance)
        win_deg = (chance / 100.0) * 360.0

        if is_win:
            stop_deg = random.uniform(2.0, max(2.5, win_deg - 2.0))
        else:
            stop_deg = random.uniform(min(357.5, win_deg + 2.0), 358.0)

        # Делаем 4 полных оборота + точный довод до stop_deg
        # Делаем 3 полных оборота + точный довод до stop_deg (замедленный спин)
        total_rotation = 360.0 * 3 + stop_deg
        wheel_state["spinning"] = True
        wheel_state["angle"] = 0.0
        wheel_state["speed"] = total_rotation * (1 - 0.985)

        upgrade_btn.config(state="disabled")
        message_label.config(text="🎰 КРУТИМ КОЛЕСО АПГРЕЙДА...", fg="white")

        def animate_wheel():
            if not upgrade_window or not upgrade_window.winfo_exists():
                wheel_state["spinning"] = False
                return

            if wheel_state["speed"] > 0.12:
                wheel_state["angle"] += wheel_state["speed"]
                wheel_state["speed"] *= 0.985

                sector = int((wheel_state["angle"] % 360.0) // 30)
                if sector != wheel_state["last_sector"]:
                    wheel_state["last_sector"] = sector
                    play_sound("tick")

                draw_upgrade_wheel(chance, wheel_state["angle"] % 360.0, is_mystery=is_mystery)
                upgrade_window.after(16, animate_wheel)
            else:
                draw_upgrade_wheel(chance, stop_deg, is_mystery=is_mystery)
                wheel_state["spinning"] = False
                if upgrade_btn.winfo_exists():
                    upgrade_btn.config(state="normal")

                if is_win:
                    play_sound("legendary" if is_mystery else "win")
                else:
                    play_sound("lose")
                    message_label.config(
                        text="💥 НЕУДАЧА! Стрелка остановилась в тёмной зоне!",
                        fg="#ff5555"
                    )

                    if is_mystery:
                        clean_name = source_item[0].replace("[x3] ", "")
                        new_item = [
                            f"[x3] {clean_name}",
                            source_item[1],
                            source_item[2] * 3,
                            source_item[3]
                        ]
                        inventory.append(new_item)
                        message_label.config(
                            text=f"❓ ДЖЕКПОТ! {new_item[0]} теперь стоит {new_item[2]} м.!",
                            fg="#f5c542"
                        )
                    else:
                        inventory.append(target)
                        message_label.config(
                            text=f"🎉 УСПЕХ! Получен {target[0]}!",
                            fg="#55e68a"
                        )

                    save_game()
                    update_inventory()
                    source_list.delete(0, tk.END)
                    for item in inventory:
                        source_list.insert(tk.END, f"{item[0]} ({item[2]} монет)")
                    else:
                        message_label.config(
                            text="💥 НЕУДАЧА! Стрелка остановилась в тёмной зоне!",
                            fg="#ff5555"
                        )

        animate_wheel()

    upgrade_btn = tk.Button(
        upgrade_window,
        text="⚡ ПОПЫТАТЬСЯ УЛУЧШИТЬ",
        font=("Arial", 13, "bold"),
        bg="#eab308",
        fg="black",
        width=26,
        height=2,
        command=do_upgrade
    )
    upgrade_btn.pack(pady=8)






roulette_items = []
roulette_offset = 0.0
roulette_speed = 0.0
winning_item = None
pending_drops = []
open_count = 1

CARD_WIDTH = 140
CARD_GAP = 10
STEP = CARD_WIDTH + CARD_GAP
WIN_INDEX = 35


def update_open_button_text():
    total_price = cases[selected_case]["price"] * open_count
    if open_count == 1:
        open_button.config(text=f"ОТКРЫТЬ КЕЙС ({total_price} м.)")
    else:
        open_button.config(text=f"ОТКРЫТЬ x{open_count} ({total_price} м.)")


def set_open_count(count):
    global open_count
    if opening:
        return
    open_count = count
    for cnt, btn in count_buttons.items():
        btn.config(
            bg="#eab308" if cnt == count else "#303746",
            fg="black" if cnt == count else "white"
        )
    update_open_button_text()


def show_multi_drop_window(drops):
    drop_win = tk.Toplevel(root)
    drop_win.title(f"РЕЗУЛЬТАТ ОТКРЫТИЯ (x{len(drops)})")
    drop_win.geometry("520x420")
    drop_win.resizable(False, False)
    drop_win.configure(bg="#171923")

    tk.Label(
        drop_win,
        text=f"🎉 ВЫПАЛО ПРЕДМЕТОВ: {len(drops)}",
        font=("Arial", 18, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=12)

    total_value = sum(item[2] for item in drops)
    tk.Label(
        drop_win,
        text=f"Общая стоимость дропа: {total_value} монет",
        font=("Arial", 12, "bold"),
        fg="#55e68a",
        bg="#171923"
    ).pack(pady=(0, 8))

    drops_list = tk.Listbox(
        drop_win,
        width=55,
        height=12,
        bg="#252a3a",
        fg="white",
        font=("Arial", 11),
        borderwidth=0
    )
    drops_list.pack(pady=8)

    sorted_drops = sorted(drops, key=lambda x: x[2], reverse=True)
    for i, item in enumerate(sorted_drops):
        drops_list.insert(tk.END, f"{item[0]} | {item[1]} | {item[2]} монет")
        drops_list.itemconfig(i, fg=rarity_colors[item[1]])

    tk.Button(
        drop_win,
        text="ЗАБРАТЬ ВСЁ В ИНВЕНТАРЬ",
        font=("Arial", 12, "bold"),
        bg="#55bb77",
        fg="black",
        width=26,
        height=2,
        command=drop_win.destroy
    ).pack(pady=10)


def draw_roulette():
    roulette_canvas.delete("all")

    for i, item in enumerate(roulette_items):
        x1 = i * STEP - roulette_offset
        x2 = x1 + CARD_WIDTH

        if x2 < -50 or x1 > 700:
            continue

        color = rarity_colors[item[1]]

        roulette_canvas.create_rectangle(
            x1, 10, x2, 100,
            fill="#1e2230", outline=color, width=2
        )
        roulette_canvas.create_rectangle(
            x1, 88, x2, 100,
            fill=color, outline=""
        )

        parts = item[0].split(" | ")
        weapon = parts[0]
        skin_name = parts[1] if len(parts) > 1 else ""

        roulette_canvas.create_text(
            x1 + CARD_WIDTH / 2, 35,
            text=weapon, fill="white", font=("Arial", 10, "bold")
        )
        roulette_canvas.create_text(
            x1 + CARD_WIDTH / 2, 58,
            text=skin_name, fill=color, font=("Arial", 9, "bold")
        )
        roulette_canvas.create_text(
            x1 + CARD_WIDTH / 2, 76,
            text=f"{item[2]} м.", fill="#aaaaaa", font=("Arial", 8)
        )

    roulette_canvas.create_line(
        325, 0, 325, 110,
        fill="#f5c542", width=3
    )

last_tick_index = -1

def open_case():
    global balance, opening, roulette_items, roulette_offset, roulette_speed, winning_item, pending_drops

    if opening:
        return

    price_per_case = cases[selected_case]["price"]
    total_price = price_per_case * open_count

    if balance < total_price:
        result_label.config(text=f"НЕ ХВАТАЕТ МОНЕТ! Нужно {total_price} м.", fg="#ff5555")
        return

    balance -= total_price
    save_game()
    update_balance()

    opening = True
    open_button.config(state="disabled")
    result_label.config(text=f"ОТКРЫВАЕМ КЕЙСОВ: x{open_count}...", fg="white")

    skins = cases[selected_case]["skins"]
    weights = [s[3] for s in skins]

    pending_drops = [list(s) for s in random.choices(skins, weights=weights, k=open_count)]
    # В рулетке показываем самый дорогой предмет из выпавших
    winning_item = max(pending_drops, key=lambda x: x[2])

    roulette_items = random.choices(skins, weights=weights, k=45)
    roulette_items[WIN_INDEX] = winning_item

    roulette_offset = 0.0
    random_shift = random.randint(-45, 45)
    target_offset = (WIN_INDEX * STEP + CARD_WIDTH / 2) - 325 + random_shift
    roulette_speed = target_offset * (1 - 0.985)
    global last_tick_index
    last_tick_index = -1
    animate_roulette()

   


def animate_roulette():
    global roulette_offset, roulette_speed, last_tick_index

    if roulette_speed > 0.15:
        roulette_offset += roulette_speed
        roulette_speed *= 0.985

        current_index = int((roulette_offset + 325) // STEP)
        if current_index != last_tick_index:
            last_tick_index = current_index
            play_sound("tick")

        draw_roulette()
        root.after(16, animate_roulette)
    else:
        finish_opening()




def finish_opening():
    global opening, pending_drops

    inventory.extend(pending_drops)
    save_game()
    update_inventory()

    if len(pending_drops) == 1:
        result_label.config(
            text=f"ВЫПАЛО: {winning_item[0]} ({winning_item[1]} | {winning_item[2]} монет)",
            fg=rarity_colors[winning_item[1]]
        )
    else:
        total_val = sum(item[2] for item in pending_drops)
        result_label.config(
            text=f"ЛУЧШИЙ ДРОП (x{len(pending_drops)}): {winning_item[0]} | Всего на {total_val} м.",
            fg=rarity_colors[winning_item[1]]
        )
        show_multi_drop_window(pending_drops)

    pending_drops = []
    if winning_item[1] in ("Легендарный", "Эпический"):
        play_sound("legendary")
    else:
        play_sound("win")

    opening = False
    open_button.config(state="normal")


count_frame = tk.Frame(root, bg="#171923")
count_frame.pack(before=roulette_canvas, pady=(4, 2))

tk.Label(
    count_frame,
    text="Количество:",
    font=("Arial", 10, "bold"),
    fg="#aaaaaa",
    bg="#171923"
).pack(side="left", padx=5)

count_buttons = {}
for cnt in (1, 3, 5, 10):
    btn = tk.Button(
        count_frame,
        text=f"x{cnt}",
        font=("Arial", 10, "bold"),
        width=5,
        bg="#eab308" if cnt == 1 else "#303746",
        fg="black" if cnt == 1 else "white",
        command=lambda c=cnt: set_open_count(c)
    )
    btn.pack(side="left", padx=3)
    count_buttons[cnt] = btn

open_button = tk.Button(
    root,
    text="ОТКРЫТЬ КЕЙС",
    font=("Arial", 15, "bold"),
    bg="#eab308",
    fg="black",
    width=26,
    height=2,
    command=open_case
)
open_button.pack(before=roulette_canvas, pady=6)

update_balance()
choose_case("Базовый")
update_open_button_text()

PROMOCODES = {
    "START": {"type": "coins", "value": 1000, "desc": "+1000 монет"},
    "SHADOW": {"type": "coins", "value": 5000, "desc": "+5000 монет"},
    "RICH": {"type": "coins", "value": 25000, "desc": "+25000 монет"},
    "DRAGON": {"type": "skin", "value": ("AWP | Dragon Lore", "Эпический", 28000, 12), "desc": "Скин AWP | Dragon Lore"},
    "ADMIN777": {"type": "coins", "value": 100000, "desc": "+100000 монет"}
    
}

promo_window = None
contract_window = None
battle_window = None
leaderboard_window = None


def open_promo():
    global promo_window
    if promo_window is not None and promo_window.winfo_exists():
        promo_window.lift()
        return

    promo_window = tk.Toplevel(root)
    promo_window.title("ПРОМОКОДЫ")
    promo_window.geometry("420x260")
    promo_window.resizable(False, False)
    promo_window.configure(bg="#171923")

    tk.Label(
        promo_window,
        text="🎁 ВВЕДИ ПРОМОКОД",
        font=("Arial", 18, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=15)

    promo_entry = tk.Entry(
        promo_window,
        font=("Arial", 14, "bold"),
        width=20,
        justify="center",
        bg="#252a3a",
        fg="white",
        insertbackground="white"
    )
    promo_entry.pack(pady=10)
    promo_entry.focus()

    status_label = tk.Label(
        promo_window,
        text="Доступны коды на монеты и редкие скины!",
        font=("Arial", 10, "bold"),
        fg="#aaaaaa",
        bg="#171923"
    )
    status_label.pack(pady=8)

    def activate_promo():
        global balance
        code = promo_entry.get().strip().upper()

        if not code:
            status_label.config(text="Сначала введи код!", fg="#ff5555")
            return

        if code in used_promos:
            status_label.config(text="Этот промокод уже активирован!", fg="#ff5555")
            return

        if code not in PROMOCODES:
            status_label.config(text="Неверный промокод!", fg="#ff5555")
            return

        reward = PROMOCODES[code]
        used_promos.append(code)

        if reward["type"] == "coins":
            balance += reward["value"]
            update_balance()
        elif reward["type"] == "skin":
            inventory.append(reward["value"])
            update_inventory()

        save_game()
        promo_entry.delete(0, tk.END)
        status_label.config(
            text=f"🎉 УСПЕХ! Получено: {reward['desc']}",
            fg="#55e68a"
        )

    tk.Button(
        promo_window,
        text="АКТИВИРОВАТЬ",
        font=("Arial", 12, "bold"),
        bg="#55bb77",
        fg="black",
        width=18,
        height=2,
        command=activate_promo
    ).pack(pady=10)

menu_frame = tk.Frame(root, bg="#171923")
menu_frame.pack(before=shop, pady=8)
def open_contracts():
    global contract_window
    if contract_window is not None and contract_window.winfo_exists():
        contract_window.lift()
        return

    contract_window = tk.Toplevel(root)
    contract_window.title("КОНТРАКТЫ ОБМЕНА (TRADE-UP)")
    contract_window.geometry("760x560")
    contract_window.resizable(False, False)
    contract_window.configure(bg="#171923")

    tk.Label(
        contract_window,
        text="📜 КОНТРАКТЫ ОБМЕНА",
        font=("Arial", 22, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=(12, 4))

    tk.Label(
        contract_window,
        text="Добавь 5 или 10 скинов ОДНОЙ редкости, чтобы получить скин следующей редкости!",
        font=("Arial", 10, "bold"),
        fg="#aaaaaa",
        bg="#171923"
    ).pack(pady=(0, 10))

    RARITY_ORDER = ("Обычный", "Необычный", "Редкий", "Эпический", "Легендарный")

    # Собираем все уникальные скины по редкостям
    skins_by_rarity = {r: {} for r in RARITY_ORDER}
    for c in cases.values():
        for s in c["skins"]:
            r = s[1]
            if r in skins_by_rarity:
                name = s[0]
                if name not in skins_by_rarity[r] or s[2] > skins_by_rarity[r][name][2]:
                    skins_by_rarity[r][name] = list(s)

    selected_indices = []  # Индексы предметов из inventory, положенных в контракт

    main_frame = tk.Frame(contract_window, bg="#171923")
    main_frame.pack(pady=5)

    # Левый список: твой инвентарь
    left_frame = tk.Frame(main_frame, bg="#171923")
    left_frame.pack(side="left", padx=15)

    tk.Label(
        left_frame,
        text="Твой инвентарь (кликни для добавления):",
        font=("Arial", 11, "bold"),
        fg="white",
        bg="#171923"
    ).pack()

    inv_box = tk.Listbox(
        left_frame,
        width=38,
        height=13,
        bg="#252a3a",
        fg="white",
        font=("Arial", 10),
        borderwidth=0,
        selectbackground="#5555aa"
    )
    inv_box.pack(pady=5)

    # Правый список: слоты контракта
    right_frame = tk.Frame(main_frame, bg="#171923")
    right_frame.pack(side="left", padx=15)

    contract_count_label = tk.Label(
        right_frame,
        text="В контракте: 0 / 10 (нужно 5 или 10)",
        font=("Arial", 11, "bold"),
        fg="#38bdf8",
        bg="#171923"
    )
    contract_count_label.pack()

    contract_box = tk.Listbox(
        right_frame,
        width=38,
        height=13,
        bg="#252a3a",
        fg="white",
        font=("Arial", 10),
        borderwidth=0,
        selectbackground="#bb5555"
    )
    contract_box.pack(pady=5)

    status_label = tk.Label(
        contract_window,
        text="Выбери первый скин из инвентаря слева",
        font=("Arial", 11, "bold"),
        fg="white",
        bg="#171923"
    )
    status_label.pack(pady=8)

    def refresh_lists():
        inv_box.delete(0, tk.END)
        contract_box.delete(0, tk.END)

        # Доступные предметы (те, что ещё не в контракте)
        available_map = []
        for idx, item in enumerate(inventory):
            if idx not in selected_indices:
                available_map.append(idx)
                pos = inv_box.size()
                inv_box.insert(tk.END, f"{item[0]} | {item[1]} ({item[2]} м.)")
                inv_box.itemconfig(pos, fg=rarity_colors.get(item[1], "white"))

        inv_box.available_map = available_map

        # Предметы в контракте
        for pos, idx in enumerate(selected_indices):
            item = inventory[idx]
            contract_box.insert(tk.END, f"{pos + 1}. {item[0]} ({item[2]} м.)")
            contract_box.itemconfig(pos, fg=rarity_colors.get(item[1], "white"))

        cnt = len(selected_indices)
        if cnt > 0:
            cur_rarity = inventory[selected_indices[0]][1]
            next_rarity = RARITY_ORDER[RARITY_ORDER.index(cur_rarity) + 1]
            total_in = sum(inventory[i][2] for i in selected_indices)
            contract_count_label.config(
                text=f"В контракте: {cnt} / 10 | {cur_rarity} ➔ {next_rarity}",
                fg=rarity_colors[next_rarity]
            )
            status_label.config(
                text=f"Сумма вложенных скинов: {total_in} монет (нужно 5 или 10 шт.)",
                fg="#aaaaaa"
            )
        else:
            contract_count_label.config(
                text="В контракте: 0 / 10 (нужно 5 или 10)",
                fg="#38bdf8"
            )

    def add_to_contract(event=None):
        sel = inv_box.curselection()
        if not sel:
            return

        if len(selected_indices) >= 10:
            status_label.config(text="Максимум 10 предметов в контракте!", fg="#ff5555")
            return

        real_idx = inv_box.available_map[sel[0]]
        item = inventory[real_idx]
        rarity = item[1]

        if rarity == "Легендарный":
            status_label.config(text="Легендарные скины нельзя улучшить контрактом!", fg="#ff5555")
            return

        if selected_indices:
            req_rarity = inventory[selected_indices[0]][1]
            if rarity != req_rarity:
                status_label.config(
                    text=f"Нужны только скины редкости «{req_rarity}»!",
                    fg="#ff5555"
                )
                return

        selected_indices.append(real_idx)
        refresh_lists()

    def remove_from_contract(event=None):
        sel = contract_box.curselection()
        if not sel:
            return
        selected_indices.pop(sel[0])
        refresh_lists()

    def clear_contract():
        selected_indices.clear()
        refresh_lists()
        status_label.config(text="Контракт очищен", fg="#aaaaaa")

    def execute_contract():
        cnt = len(selected_indices)
        if cnt not in (5, 10):
            status_label.config(
                text=f"Нужно ровно 5 или 10 скинов! Сейчас: {cnt}",
                fg="#ff5555"
            )
            return

        cur_rarity = inventory[selected_indices[0]][1]
        next_rarity = RARITY_ORDER[RARITY_ORDER.index(cur_rarity) + 1]
        total_value = sum(inventory[i][2] for i in selected_indices)

        # Целевая стоимость результата (с небольшим бонусом при обмене 10 штук)
        multiplier = 1.15 if cnt == 10 else 1.05
        target_value = total_value * multiplier

        candidates = list(skins_by_rarity[next_rarity].values())
        if not candidates:
            status_label.config(text="Нет доступных скинов для награды!", fg="#ff5555")
            return

        # Подбираем пул из 3 ближайших по цене скинов следующей редкости
        candidates.sort(key=lambda x: abs(x[2] - target_value))
        pool = candidates[:3]
        reward_skin = list(random.choice(pool))

        # Удаляем использованные скины из инвентаря (с конца, чтобы не сбить индексы)
        for idx in sorted(selected_indices, reverse=True):
            inventory.pop(idx)

        selected_indices.clear()
        inventory.append(reward_skin)

        save_game()
        update_inventory()
        refresh_lists()

        status_label.config(
            text=f"🎉 КОНТРАКТ ВЫПОЛНЕН! Получен: {reward_skin[0]} ({reward_skin[2]} м.)",
            fg=rarity_colors[reward_skin[1]]
        )

    inv_box.bind("<Double-Button-1>", add_to_contract)
    contract_box.bind("<Double-Button-1>", remove_from_contract)

    btns_row = tk.Frame(contract_window, bg="#171923")
    btns_row.pack(pady=8)

    tk.Button(
        btns_row,
        text="➕ ДОБАВИТЬ",
        font=("Arial", 10, "bold"),
        bg="#5555aa",
        fg="white",
        width=14,
        command=add_to_contract
    ).pack(side="left", padx=5)

    tk.Button(
        btns_row,
        text="➖ УБРАТЬ",
        font=("Arial", 10, "bold"),
        bg="#303746",
        fg="white",
        width=14,
        command=remove_from_contract
    ).pack(side="left", padx=5)

    tk.Button(
        btns_row,
        text="🗑 ОЧИСТИТЬ",
        font=("Arial", 10, "bold"),
        bg="#bb5555",
        fg="white",
        width=14,
        command=clear_contract
    ).pack(side="left", padx=5)

    tk.Button(
        contract_window,
        text="📜 ПОДПИСАТЬ КОНТРАКТ",
        font=("Arial", 13, "bold"),
        bg="#eab308",
        fg="black",
        width=26,
        height=2,
        command=execute_contract
    ).pack(pady=6)

    refresh_lists()
menu_frame = tk.Frame(root, bg="#171923")
menu_frame.pack(before=shop, pady=8)

inventory_button = tk.Button(
    menu_frame,
    text="🎒 ИНВЕНТАРЬ",
    font=("Arial", 10, "bold"),
    bg="#5555aa",
    fg="white",
    width=13,
    height=2,
    command=open_inventory
)
inventory_button.pack(side="left", padx=4)

upgrade_button = tk.Button(
    menu_frame,
    text="⚡ АПГРЕЙДЫ",
    font=("Arial", 10, "bold"),
    bg="#a855f7",
    fg="white",
    width=13,
    height=2,
    command=open_upgrades
)
upgrade_button.pack(side="left", padx=4)

promo_button = tk.Button(
    menu_frame,
    text="🎁 ПРОМОКОД",
    font=("Arial", 10, "bold"),
    bg="#10b981",
    fg="white",
    width=13,
    height=2,
    command=open_promo
)
promo_button.pack(side="left", padx=4)

contract_button = tk.Button(
    menu_frame,
    text="📜 КОНТРАКТЫ",
    font=("Arial", 10, "bold"),
    bg="#f59e0b",
    fg="black",
    width=13,
    height=2,
    command=open_contracts
)
contract_button.pack(side="left", padx=4)





roulette_canvas.create_line(325, 0, 325, 110, fill="#f5c542", width=3)
def open_case_battle():
    global battle_window
    if battle_window is not None and battle_window.winfo_exists():
        battle_window.lift()
        return

    battle_window = tk.Toplevel(root)
    battle_window.title("⚔️ БИТВА КЕЙСОВ (CASE BATTLE)")
    battle_window.geometry("820x640")
    battle_window.resizable(False, False)
    battle_window.configure(bg="#171923")

    tk.Label(
        battle_window,
        text="⚔️ БИТВА КЕЙСОВ ПРОТИВ БОТА",
        font=("Arial", 22, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=(12, 6))

    # Панель настроек битвы (выбор кейса и раундов)
    setup_frame = tk.Frame(battle_window, bg="#171923")
    setup_frame.pack(pady=6)

    tk.Label(
        setup_frame,
        text="Кейс:",
        font=("Arial", 11, "bold"),
        fg="white",
        bg="#171923"
    ).pack(side="left", padx=5)

    case_var = tk.StringVar(value=selected_case)
    case_menu = tk.OptionMenu(setup_frame, case_var, *cases.keys())
    case_menu.config(
        font=("Arial", 11, "bold"),
        bg="#303746",
        fg="white",
        activebackground="#eab308",
        activeforeground="black",
        highlightthickness=0,
        width=14
    )
    case_menu.pack(side="left", padx=8)

    tk.Label(
        setup_frame,
        text="Раундов:",
        font=("Arial", 11, "bold"),
        fg="white",
        bg="#171923"
    ).pack(side="left", padx=5)

    rounds_var = tk.IntVar(value=3)
    for r_cnt in (1, 3, 5):
        rb = tk.Radiobutton(
            setup_frame,
            text=f"{r_cnt}",
            variable=rounds_var,
            value=r_cnt,
            font=("Arial", 11, "bold"),
            bg="#171923",
            fg="#eab308",
            selectcolor="#252a3a",
            activebackground="#171923"
        )
        rb.pack(side="left", padx=4)

    cost_label = tk.Label(
        battle_window,
        text="",
        font=("Arial", 12, "bold"),
        fg="#55e68a",
        bg="#171923"
    )
    cost_label.pack(pady=4)

    def update_battle_cost(*args):
        c_name = case_var.get()
        r_cnt = rounds_var.get()
        total = cases[c_name]["price"] * r_cnt
        cost_label.config(text=f"Стоимость входа: {total} монет ({r_cnt}x {c_name})")

    case_var.trace_add("write", update_battle_cost)
    rounds_var.trace_add("write", update_battle_cost)
    update_battle_cost()

    # Поле битвы: две колонки (Игрок против Бота)
    arena_frame = tk.Frame(battle_window, bg="#171923")
    arena_frame.pack(pady=10)

    # Колонка игрока
    player_col = tk.Frame(arena_frame, bg="#1e2230", bd=2, relief="groove")
    player_col.pack(side="left", padx=12)

    player_title = tk.Label(
        player_col,
        text=f"👤 {current_user or 'Игрок'} — 0 м.",
        font=("Arial", 13, "bold"),
        fg="#38bdf8",
        bg="#1e2230",
        width=32
    )
    player_title.pack(pady=6)

    player_canvas = tk.Canvas(
        player_col,
        width=360,
        height=95,
        bg="#252a3a",
        highlightthickness=1,
        highlightbackground="#38bdf8"
    )
    player_canvas.pack(padx=10, pady=5)

    player_drops_box = tk.Listbox(
        player_col,
        width=40,
        height=6,
        bg="#171923",
        fg="white",
        font=("Arial", 9),
        borderwidth=0
    )
    player_drops_box.pack(padx=10, pady=8)

    # Колонка бота
    bot_col = tk.Frame(arena_frame, bg="#1e2230", bd=2, relief="groove")
    bot_col.pack(side="left", padx=12)

    bot_title = tk.Label(
        bot_col,
        text="🤖 Бот Shadow — 0 м.",
        font=("Arial", 13, "bold"),
        fg="#ff5555",
        bg="#1e2230",
        width=32
    )
    bot_title.pack(pady=6)

    bot_canvas = tk.Canvas(
        bot_col,
        width=360,
        height=95,
        bg="#252a3a",
        highlightthickness=1,
        highlightbackground="#ff5555"
    )
    bot_canvas.pack(padx=10, pady=5)

    bot_drops_box = tk.Listbox(
        bot_col,
        width=40,
        height=6,
        bg="#171923",
        fg="white",
        font=("Arial", 9),
        borderwidth=0
    )
    bot_drops_box.pack(padx=10, pady=8)

    battle_status = tk.Label(
        battle_window,
        text="Выбери кейс, раунды и начни битву!",
        font=("Arial", 13, "bold"),
        fg="white",
        bg="#171923"
    )
    battle_status.pack(pady=8)

    battle_state = {
        "running": False,
        "round": 0,
        "max_rounds": 3,
        "case_name": "Базовый",
        "player_drops": [],
        "bot_drops": [],
        "offset": 0.0,
        "speed": 0.0,
        "p_items": [],
        "b_items": [],
        "p_win": None,
        "b_win": None,
        "last_tick": -1
    }

    B_CARD_W = 110
    B_GAP = 8
    B_STEP = B_CARD_W + B_GAP
    B_WIN_IDX = 26

    def draw_mini_roulette(canvas, items, offset):
        canvas.delete("all")
        for i, item in enumerate(items):
            x1 = i * B_STEP - offset
            x2 = x1 + B_CARD_W
            if x2 < -30 or x1 > 390:
                continue

            color = rarity_colors[item[1]]
            canvas.create_rectangle(x1, 8, x2, 87, fill="#1e2230", outline=color, width=2)
            canvas.create_rectangle(x1, 77, x2, 87, fill=color, outline="")

            parts = item[0].split(" | ")
            w_name = parts[0]
            s_name = parts[1] if len(parts) > 1 else ""

            canvas.create_text(x1 + B_CARD_W / 2, 28, text=w_name, fill="white", font=("Arial", 8, "bold"))
            canvas.create_text(x1 + B_CARD_W / 2, 46, text=s_name, fill=color, font=("Arial", 8, "bold"))
            canvas.create_text(x1 + B_CARD_W / 2, 64, text=f"{item[2]} м.", fill="#aaaaaa", font=("Arial", 7))

        canvas.create_line(180, 0, 180, 95, fill="#f5c542", width=2)

    def finish_battle():
        battle_state["running"] = False
        if start_battle_btn.winfo_exists():
            start_battle_btn.config(state="normal")

        p_sum = sum(x[2] for x in battle_state["player_drops"])
        b_sum = sum(x[2] for x in battle_state["bot_drops"])
        all_loot = battle_state["player_drops"] + battle_state["bot_drops"]

        if p_sum > b_sum:
            inventory.extend(all_loot)
            save_game()
            update_inventory()
            play_sound("legendary")
            battle_status.config(
                text=f"🏆 ПОБЕДА! ({p_sum} vs {b_sum}) Ты забрал ВСЕ {len(all_loot)} скинов на {p_sum + b_sum} м.!",
                fg="#55e68a"
            )
        elif b_sum > p_sum:
            play_sound("lose")
            battle_status.config(
                text=f"💀 ПОРАЖЕНИЕ! ({p_sum} vs {b_sum}) Бот забрал весь дроп!",
                fg="#ff5555"
            )
        else:
            global balance
            refund = cases[battle_state["case_name"]]["price"] * battle_state["max_rounds"]
            balance += refund
            save_game()
            update_balance()
            play_sound("win")
            battle_status.config(
                text=f"🤝 НИЧЬЯ! ({p_sum} vs {b_sum}) Ставка {refund} м. возвращена!",
                fg="#f5c542"
            )

    def start_next_round():
        if not battle_window or not battle_window.winfo_exists():
            battle_state["running"] = False
            return

        if battle_state["round"] >= battle_state["max_rounds"]:
            finish_battle()
            return

        battle_state["round"] += 1
        r_num = battle_state["round"]
        m_num = battle_state["max_rounds"]
        battle_status.config(text=f"⚔️ Раунд {r_num} из {m_num}...", fg="white")

        skins = cases[battle_state["case_name"]]["skins"]
        weights = [s[3] for s in skins]

        p_win = list(random.choices(skins, weights=weights, k=1)[0])
        b_win = list(random.choices(skins, weights=weights, k=1)[0])

        p_items = random.choices(skins, weights=weights, k=34)
        b_items = random.choices(skins, weights=weights, k=34)
        p_items[B_WIN_IDX] = p_win
        b_items[B_WIN_IDX] = b_win

        battle_state["p_win"] = p_win
        battle_state["b_win"] = b_win
        battle_state["p_items"] = p_items
        battle_state["b_items"] = b_items
        battle_state["offset"] = 0.0
        battle_state["last_tick"] = -1

        target_offset = (B_WIN_IDX * B_STEP + B_CARD_W / 2) - 180
        battle_state["speed"] = target_offset * (1 - 0.975)

        animate_battle_round()

    def animate_battle_round():
        if not battle_window or not battle_window.winfo_exists():
            battle_state["running"] = False
            return

        if battle_state["speed"] > 0.2:
            battle_state["offset"] += battle_state["speed"]
            battle_state["speed"] *= 0.975

            cur_idx = int((battle_state["offset"] + 180) // B_STEP)
            if cur_idx != battle_state["last_tick"]:
                battle_state["last_tick"] = cur_idx
                play_sound("tick")

            draw_mini_roulette(player_canvas, battle_state["p_items"], battle_state["offset"])
            draw_mini_roulette(bot_canvas, battle_state["b_items"], battle_state["offset"])
            battle_window.after(16, animate_battle_round)
        else:
            p_win = battle_state["p_win"]
            b_win = battle_state["b_win"]
            battle_state["player_drops"].append(p_win)
            battle_state["bot_drops"].append(b_win)

            player_drops_box.insert(tk.END, f"R{battle_state['round']}: {p_win[0]} ({p_win[2]} м.)")
            player_drops_box.itemconfig(tk.END, fg=rarity_colors[p_win[1]])

            bot_drops_box.insert(tk.END, f"R{battle_state['round']}: {b_win[0]} ({b_win[2]} м.)")
            bot_drops_box.itemconfig(tk.END, fg=rarity_colors[b_win[1]])

            p_sum = sum(x[2] for x in battle_state["player_drops"])
            b_sum = sum(x[2] for x in battle_state["bot_drops"])
            player_title.config(text=f"👤 {current_user or 'Игрок'} — {p_sum} м.")
            bot_title.config(text=f"🤖 Бот Shadow — {b_sum} м.")

            play_sound("win")
            battle_window.after(700, start_next_round)

    def start_battle():
        global balance
        if battle_state["running"]:
            return

        c_name = case_var.get()
        r_cnt = rounds_var.get()
        total_cost = cases[c_name]["price"] * r_cnt

        if balance < total_cost:
            battle_status.config(text=f"Не хватает монет! Нужно {total_cost} м.", fg="#ff5555")
            return

        balance -= total_cost
        save_game()
        update_balance()

        player_drops_box.delete(0, tk.END)
        bot_drops_box.delete(0, tk.END)
        player_title.config(text=f"👤 {current_user or 'Игрок'} — 0 м.")
        bot_title.config(text="🤖 Бот Shadow — 0 м.")

        battle_state["running"] = True
        battle_state["round"] = 0
        battle_state["max_rounds"] = r_cnt
        battle_state["case_name"] = c_name
        battle_state["player_drops"] = []
        battle_state["bot_drops"] = []

        start_battle_btn.config(state="disabled")
        start_next_round()

    start_battle_btn = tk.Button(
        battle_window,
        text="⚔️ НАЧАТЬ БИТВУ",
        font=("Arial", 14, "bold"),
        bg="#eab308",
        fg="black",
        width=24,
        height=2,
        command=start_battle
    )
    start_battle_btn.pack(pady=6)
battle_button = tk.Button(
    menu_frame,
    text="⚔️ БИТВА",
    font=("Arial", 10, "bold"),
    bg="#ef4444",
    fg="white",
    width=12,
    height=2,
    command=open_case_battle
)
battle_button.pack(side="left", padx=4)
def open_leaderboard():
    global leaderboard_window
    if leaderboard_window is not None and leaderboard_window.winfo_exists():
        leaderboard_window.lift()
        return

    load_db()
    save_game()

    leaderboard_window = tk.Toplevel(root)
    leaderboard_window.title("🏆 ТАБЛИЦА ЛИДЕРОВ — ТОП БОГАЧЕЙ")
    leaderboard_window.geometry("720x500")
    leaderboard_window.resizable(False, False)
    leaderboard_window.configure(bg="#171923")

    tk.Label(
        leaderboard_window,
        text="🏆 ТОП БОГАЧЕЙ SHADOW CASES",
        font=("Arial", 20, "bold"),
        fg="#f5c542",
        bg="#171923"
    ).pack(pady=(14, 4))

    tk.Label(
        leaderboard_window,
        text="Рейтинг по общему капиталу (Баланс + Стоимость всех скинов)",
        font=("Arial", 10, "bold"),
        fg="#aaaaaa",
        bg="#171923"
    ).pack(pady=(0, 10))

    # Собираем и сортируем статистику по всем аккаунтам из базы
    players_stats = []
    for uname, udata in users_db.items():
        u_bal = int(udata.get("balance", 0))
        u_inv = udata.get("inventory", [])
        inv_val = sum(int(item[2]) for item in u_inv if len(item) >= 3)
        total_wealth = u_bal + inv_val

        best_skin = "—"
        if u_inv:
            top_item = max(u_inv, key=lambda x: x[2] if len(x) >= 3 else 0)
            best_skin = f"{top_item[0]} ({top_item[2]} м.)"

        players_stats.append({
            "username": uname,
            "balance": u_bal,
            "inv_val": inv_val,
            "total": total_wealth,
            "items_count": len(u_inv),
            "best_skin": best_skin
        })

    players_stats.sort(key=lambda x: x["total"], reverse=True)

    list_frame = tk.Frame(leaderboard_window, bg="#171923")
    list_frame.pack(pady=5)

    lb_box = tk.Listbox(
        list_frame,
        width=82,
        height=14,
        bg="#252a3a",
        fg="white",
        font=("Consolas", 10, "bold"),
        borderwidth=0,
        selectbackground="#303746"
    )
    lb_box.pack(padx=10, pady=5)

    medals = {0: "🥇", 1: "🥈", 2: "🥉"}

    if not players_stats:
        lb_box.insert(tk.END, "Пока нет зарегистрированных игроков.")
    else:
        for idx, p in enumerate(players_stats):
            rank_str = medals.get(idx, f"#{idx + 1}")
            you_tag = " (ВЫ)" if p["username"] == current_user else ""
            line = (
                f"{rank_str} {p['username']}{you_tag} | "
                f"Капитал: {p['total']} м. "
                f"(Баланс: {p['balance']} | Инв: {p['inv_val']} [{p['items_count']} шт.])"
            )
            lb_box.insert(tk.END, line)

            if p["username"] == current_user:
                lb_box.itemconfig(idx, fg="#38bdf8")
            elif idx == 0:
                lb_box.itemconfig(idx, fg="#f5c542")
            elif idx == 1:
                lb_box.itemconfig(idx, fg="#e2e8f0")
            elif idx == 2:
                lb_box.itemconfig(idx, fg="#cd7f32")

    # Показываем самый дорогой скин лидера или текущего игрока
    my_stat = next((p for p in players_stats if p["username"] == current_user), None)
    if my_stat:
        tk.Label(
            leaderboard_window,
            text=f"💎 Твой лучший предмет: {my_stat['best_skin']}",
            font=("Arial", 11, "bold"),
            fg="#55e68a",
            bg="#171923"
        ).pack(pady=8)

    tk.Button(
        leaderboard_window,
        text="ЗАКРЫТЬ",
        font=("Arial", 11, "bold"),
        bg="#303746",
        fg="white",
        width=18,
        height=2,
        command=leaderboard_window.destroy
    ).pack(pady=6)
def toggle_sound():
    global sound_enabled
    sound_enabled = not sound_enabled
    sound_btn.config(
        text="🔊 ЗВУК: ВКЛ" if sound_enabled else "🔇 ЗВУК: ВЫКЛ",
        fg="#55e68a" if sound_enabled else "#aaaaaa"
    )
    if sound_enabled:
        play_sound("click")


def logout():
    if opening:
        return

    if inventory_window is not None and inventory_window.winfo_exists():
        close_inventory()

    for window in (
        upgrade_window,
        promo_window,
        contract_window,
        battle_window,
        leaderboard_window,
    ):
        if window is not None and window.winfo_exists():
            window.destroy()

    show_auth_window()


tk.Button(
    bottom_frame,
    text="🏆 ТОП БОГАЧЕЙ",
    font=("Arial", 11, "bold"),
    bg="#eab308",
    fg="black",
    width=17,
    height=2,
    command=open_leaderboard
).pack(side="left", padx=6)

sound_btn = tk.Button(
    bottom_frame,
    text="🔊 ЗВУК: ВКЛ",
    font=("Arial", 11, "bold"),
    bg="#303746",
    fg="#55e68a",
    width=14,
    height=2,
    command=toggle_sound
)
sound_btn.pack(side="left", padx=6)

tk.Button(
    bottom_frame,
    text="🚪 СМЕНИТЬ АККАУНТ",
    font=("Arial", 11, "bold"),
    bg="#303746",
    fg="white",
    width=21,
    height=2,
    command=logout
).pack(side="left", padx=6)

show_auth_window()
root.mainloop()
