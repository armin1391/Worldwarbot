import keyboards
import database
import reports
import country_equipment

send_message = None
edit_message = None


def setup(send_message_function, edit_message_function):
    global send_message
    global edit_message

    send_message = send_message_function
    edit_message = edit_message_function


# سبد خرید موقت کاربران
carts = {}

# کاربرانی که منتظر تعداد دلخواه هستند
waiting_custom_quantity = {}


# نام دسته‌ها
CATEGORY_NAMES = {
    "ground": "⚔️ نیروی زمینی",
    "air": "✈️ جنگنده‌ها",
    "navy": "⚓ نیروی دریایی",
    "missiles": "🚀 موشک‌ها",
    "drones": "🛬 پهپادها",
    "helicopters": "🚁 بالگردها",
    "defense": "🛡️ پدافند",
    "tanks": "🚜 تانک‌ها"
}


# پیدا کردن آیتم اختصاصی کشور
def find_item(item_id, country=None):
    return country_equipment.get_item(item_id, country)


#نمایش بازار
def show_shop(chat_id, message_id=None):
    user = database.get_or_create_user(chat_id)
    country = user.get("country")

    if not country:
        text = "❌ ابتدا باید کشور خود را انتخاب کنی."
        if message_id is not None:
            edit_message(chat_id, message_id, text)
        else:
            send_message(chat_id, text)
        return

    if not country_equipment.get_country_items(country):
        text = (
            f"⏳ تجهیزات اختصاصی کشور «{country}» هنوز به بازار اضافه نشده است.\n\n"
            "این کشور در مرحله بعدی تکمیل می‌شود."
        )
        if message_id is not None:
            edit_message(chat_id, message_id, text)
        else:
            send_message(chat_id, text)
        return

    text = (
        f"🔫 بازار تسلیحات {country}\n\n"
        "فرمانده، تجهیزات اختصاصی کشور خودت را انتخاب کن:"
    )

    keyboard = keyboards.shop_keyboard()

    keyboard["inline_keyboard"].append(
        [
            {
                "text": "🗑️ خالی کردن سبد",
                "callback_data": "shop_clear_cart"
            }
        ]
    )

    if message_id is not None:
        edit_message(
            chat_id,
            message_id,
            text,
            keyboard
        )
    else:
        send_message(
            chat_id,
            text,
            keyboard
        )


# نمایش دسته
def show_category(chat_id, message_id, category):
    user = database.get_user(chat_id)
    if user is None or not user.get("country"):
        return

    items = country_equipment.get_country_items(
        user["country"]
    ).get(category)

    if not items:
        edit_message(
            chat_id,
            message_id,
            "❌ برای کشور شما در این دسته تجهیزاتی ثبت نشده است."
        )
        return

    category_name = CATEGORY_NAMES.get(category, "🔫 بازار")
    text = (
        f"{category_name} | {user['country']}\n\n"
        "تجهیز مورد نظر را انتخاب کن:"
    )

    edit_message(
        chat_id,
        message_id,
        text,
        keyboards.shop_items_keyboard(items)
    )


# نمایش صفحه خرید آیتم
def show_item(chat_id, message_id, item, quantity=1):
    user = database.get_or_create_user(chat_id)

    total_price = item["price"] * quantity

    if user["budget"] >= total_price:
        budget_status = "✅ بودجه کافی است"
    else:
        budget_status = "❌ بودجه کافی نیست"

    text = (
        f"{item['name']}\n\n"
        f"🎯 قدرت بازی: {item.get('attack_power', 0)}"
        f" | 🛡️ دفاع بازی: {item.get('defense_power', 0)}\n"
        f"💰 بودجه شما: {user['budget']:,}\n"
        f"📦 تعداد: {quantity:,}\n"
        f"💵 قیمت واحد: {item['price']:,}\n"
        f"💳 قیمت کل: {total_price:,}\n\n"
        f"{budget_status}"
    )

    edit_message(
        chat_id,
        message_id,
        text,
        keyboards.shop_item_keyboard(item["id"])
    )


# اضافه کردن به سبد
def add_to_cart(user_id, item_id, quantity):
    user = database.get_user(user_id)
    if user is None or not user.get("country"):
        return

    item = find_item(item_id, user["country"])

    if item is None or quantity <= 0:
        return

    if user_id not in carts:
        carts[user_id] = {}

    if item_id not in carts[user_id]:
        carts[user_id][item_id] = {
            "id": item_id,
            "name": item["name"],
            "price": item["price"],
            "quantity": 0
        }

    carts[user_id][item_id]["quantity"] += quantity


# تعداد فعلی آیتم
def get_cart_quantity(user_id, item_id):
    if user_id not in carts:
        return 0

    if item_id not in carts[user_id]:
        return 0

    return carts[user_id][item_id]["quantity"]


# نمایش سبد خرید
def show_cart(chat_id, message_id):
    user = database.get_or_create_user(chat_id)

    cart = carts.get(chat_id, {})

    if not cart:
        text = (
            "🛒 سبد خرید\n\n"
            "سبد خرید شما خالی است."
        )

        edit_message(
            chat_id,
            message_id,
            text,
            {
                "inline_keyboard": [
                    [
                        {
                            "text": "🛍️ ادامه خرید",
                            "callback_data": "shop_menu"
                        }
                    ]
                ]
            }
        )

        return

    total_price = 0
    cart_items = []

    for item in cart.values():
        item_total = (
            item["price"] *
            item["quantity"]
        )

        total_price += item_total
        cart_items.append(item)

    if user["budget"] >= total_price:
        budget_status = "✅ بودجه کافی است"
    else:
        budget_status = "❌ بودجه کافی نیست"

    text = (
        "🛒 سبد خرید\n\n"
        f"💰 بودجه شما: {user['budget']:,}\n"
        f"💳 قیمت کل خرید: {total_price:,}\n\n"
        f"{budget_status}\n\n"
        "برای حذف یک آیتم، روی دکمه همان آیتم بزن:"
    )

    cart_keyboard = keyboards.cart_keyboard(cart_items)

    cart_keyboard["inline_keyboard"].append(
        [
            {
                "text": "🗑️ خالی کردن سبد",
                "callback_data": "shop_clear_cart"
            }
        ]
    )

    edit_message(
        chat_id,
        message_id,
        text,
        cart_keyboard
    )


# حذف آیتم از سبد
def remove_from_cart(user_id, item_id):
    if user_id not in carts:
        return

    if item_id in carts[user_id]:
        del carts[user_id][item_id]

    if not carts[user_id]:
        del carts[user_id]


# لغو خرید
def cancel_cart(user_id):
    if user_id in carts:
        del carts[user_id]

    if user_id in waiting_custom_quantity:
        del waiting_custom_quantity[user_id]


# تسویه خرید
def checkout(chat_id, message_id):
    user = database.get_or_create_user(chat_id)

    cart = carts.get(chat_id, {})

    if not cart:
        show_cart(
            chat_id,
            message_id
        )

        return

    if not user.get("country") or any(
        find_item(item["id"], user["country"]) is None
        for item in cart.values()
    ):
        cancel_cart(chat_id)
        edit_message(
            chat_id,
            message_id,
            "❌ سبد خرید نامعتبر بود و برای جلوگیری از خرید اشتباه پاک شد."
        )
        return

    total_price = 0

    for item in cart.values():
        total_price += (
            item["price"] *
            item["quantity"]
        )

    # بررسی بودجه
    if user["budget"] < total_price:
        text = (
            "🛒 سبد خرید\n\n"
            f"💰 بودجه شما: {user['budget']:,}\n"
            f"💳 قیمت کل خرید: {total_price:,}\n\n"
            "❌ بودجه کافی نیست!\n"
            "خرید انجام نشد."
        )

        edit_message(
            chat_id,
            message_id,
            text,
            keyboards.cart_keyboard(
                list(cart.values())
            )
        )

        return

    # کم کردن پول
    success = database.decrease_budget(
        chat_id,
        total_price
    )

    if not success:
        text = (
            "❌ خرید انجام نشد.\n\n"
            "بودجه کافی نیست."
        )

        edit_message(
            chat_id,
            message_id,
            text,
            {
                "inline_keyboard": [
                    [
                        {
                            "text": "🛒 سبد خرید",
                            "callback_data": "shop_cart"
                        }
                    ],
                    [
                        {
                            "text": "🛍️ ادامه خرید",
                            "callback_data": "shop_menu"
                        }
                    ]
                ]
            }
        )

        return

    # اضافه کردن خرید به موجودی
    for item in cart.values():
        database.add_inventory(
            chat_id,
            item["id"],
            item["quantity"]
        )

    # خرید انجام شد
    new_user = database.get_user(chat_id)

    # گزارش خرید
    purchase_items = {}

    for item in cart.values():
        purchase_items[item["id"]] = item["quantity"]

    reports.send_purchase_report(
        user["country"],
        purchase_items,
        total_price
    )

    cancel_cart(chat_id)

    text = (
        "✅ خرید با موفقیت انجام شد!\n\n"
        f"💳 مبلغ خرید: {total_price:,}\n"
        f"💰 بودجه باقی‌مانده: {new_user['budget']:,}\n\n"
        "📦 آیتم‌های خریداری‌شده به موجودی شما اضافه شدند."
    )

    edit_message(
        chat_id,
        message_id,
        text,
        {
            "inline_keyboard": [
                [
                    {
                        "text": "🛍️ ادامه خرید",
                        "callback_data": "shop_menu"
                    }
                ],
                [
                    {
                        "text": "🌍 کشور من",
                        "callback_data": "my_country"
                    }
                ]
            ]
        }
    )


# مدیریت پیام‌ها
def handle_message(message):
    chat = message.get("chat", {})

    chat_id = chat.get("id")

    text = message.get("text", "")

    if not chat_id:
        return

    # آیا کاربر منتظر تعداد دلخواه است؟
    if chat_id in waiting_custom_quantity:

        item_id = waiting_custom_quantity[chat_id]
        user = database.get_user(chat_id)
        country = user.get("country") if user else None
        item = find_item(item_id, country)

        if item is None:
            waiting_custom_quantity.pop(chat_id, None)
            send_message(chat_id, "❌ این تجهیز متعلق به کشور شما نیست.")
            return

        try:
            quantity = int(text)

        except ValueError:

            send_message(
                chat_id,
                "❌ لطفاً فقط یک عدد صحیح وارد کن."
            )

            return

        if quantity <= 0:

            send_message(
                chat_id,
                "❌ تعداد باید بیشتر از صفر باشد."
            )

            return

        add_to_cart(
            chat_id,
            item_id,
            quantity
        )

        del waiting_custom_quantity[chat_id]

        item = find_item(item_id, country)

        if item is None:
            return

        # پیام جدید می‌فرستیم چون message_id نداریم
        send_message(
            chat_id,
            (
                f"✅ تعداد {quantity:,} عدد "
                f"{item['name']} به سبد خرید اضافه شد.\n\n"
                "🛒 از دکمه سبد خرید وارد سبد شو."
            ),
            {
                "inline_keyboard": [
                    [
                        {
                            "text": "🛒 سبد خرید",
                            "callback_data": "shop_cart"
                        }
                    ],
                    [
                        {
                            "text": "🛍️ ادامه خرید",
                            "callback_data": "shop_menu"
                        }
                    ]
                ]
            }
        )

        return


# مدیریت کلیک‌ها
def handle_update(update):

    # پیام
    message = update.get("message")

    if message:
        handle_message(message)

    # کلیک دکمه
    callback_query = update.get("callback_query")

    if not callback_query:
        return

    data = callback_query.get("data")

    message = callback_query.get(
        "message",
        {}
    )

    chat = message.get(
        "chat",
        {}
    )

    chat_id = chat.get("id")

    message_id = message.get(
        "message_id"
    )

    if not chat_id or not message_id:
        return

    user = database.get_user(chat_id)
    country = user.get("country") if user else None

    # ورود به بازار
    if data == "arms_market":

        show_shop(
            chat_id,
            message_id
        )

        return

    # برگشت به منوی اصلی
    if data == "back_main_menu":

        try:

            import start

            user = database.get_user(
                chat_id
            )

            if user and user["country"]:

                start.show_main_menu(
                    chat_id,
                    user,
                    message_id
                )

        except Exception as error:

            print(
                f"Shop Back Error: {error}"
            )

        return

    # برگشت به بازار
    if data == "shop_menu":

        show_shop(
            chat_id,
            message_id
        )

        return

    # سبد خرید
    if data == "shop_cart":

        show_cart(
            chat_id,
            message_id
        )

        return

    # خالی کردن کامل سبد
    if data == "shop_clear_cart":

        cancel_cart(chat_id)

        text = (
            "🗑️ سبد خرید خالی شد."
        )

        edit_message(
            chat_id,
            message_id,
            text,
            {
                "inline_keyboard": [
                    [
                        {
                            "text": "🛍️ برگشت به بازار",
                            "callback_data": "shop_menu"
                        }
                    ],
                    [
                        {
                            "text": "🌍 منوی اصلی",
                            "callback_data": "back_main_menu"
                        }
                    ]
                ]
            }
        )

        return

    # لغو خرید
    if data == "shop_cancel":

        cancel_cart(chat_id)

        text = (
            "❌ خرید لغو شد.\n\n"
            "سبد خرید شما خالی شد."
        )

        edit_message(
            chat_id,
            message_id,
            text,
            {
                "inline_keyboard": [
                    [
                        {
                            "text": "🛍️ ادامه خرید",
                            "callback_data": "shop_menu"
                        }
                    ]
                ]
            }
        )

        return

    # تسویه خرید
    if data == "shop_checkout":

        checkout(
            chat_id,
            message_id
        )

        return

    # حذف آیتم
    if data.startswith("shop_remove_"):

        item_id = data.replace(
            "shop_remove_",
            ""
        )

        remove_from_cart(
            chat_id,
            item_id
        )

        show_cart(
            chat_id,
            message_id
        )

        return

    # تعداد دلخواه
    if data.startswith("shop_custom_"):

        item_id = data.replace(
            "shop_custom_",
            ""
        )

        item = find_item(item_id, country)

        if item is None:
            return

        waiting_custom_quantity[chat_id] = item_id

        edit_message(
            chat_id,
            message_id,
            (
                f"{item['name']}\n\n"
                "🔢 تعداد دلخواه را ارسال کن:\n\n"
                "مثلاً:\n"
                "250"
            ),
            {
                "inline_keyboard": [
                    [
                        {
                            "text": "❌ لغو",
                            "callback_data": "shop_cancel"
                        }
                    ]
                ]
            }
        )

        return

    # اضافه کردن تعداد
    if data.startswith("shop_add_"):

        parts = data.split("_")

        if len(parts) < 4:
            return

        amount = parts[2]
        item_id = "_".join(parts[3:])

        try:
            amount = int(amount)

        except ValueError:
            return

        item = find_item(item_id, country)

        if item is None:
            return

        add_to_cart(
            chat_id,
            item_id,
            amount
        )

        quantity = get_cart_quantity(
            chat_id,
            item_id
        )

        show_item(
            chat_id,
            message_id,
            item,
            quantity
        )

        return

    # کلیک روی آیتم
    if data.startswith("shop_item_"):

        item_id = data.replace(
            "shop_item_",
            ""
        )

        item = find_item(item_id, country)

        if item is None:
            return

        quantity = get_cart_quantity(
            chat_id,
            item_id
        )

        if quantity <= 0:
            quantity = 1

        show_item(
            chat_id,
            message_id,
            item,
            quantity
        )

        return

    # دسته‌ها
    category_map = {
        "shop_ground": "ground",
        "shop_air": "air",
        "shop_navy": "navy",
        "shop_missiles": "missiles",
        "shop_drones": "drones",
        "shop_helicopters": "helicopters",
        "shop_defense": "defense",
        "shop_tanks": "tanks"
    }

    if data in category_map:

        category = category_map[data]

        show_category(
            chat_id,
            message_id,
            category
        )

        return
