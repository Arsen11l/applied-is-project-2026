import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Складской учёт", layout="wide")
st.title("Учёт товаров на складе")

# --- Фильтры и поиск ---
st.subheader("Поиск и фильтрация")
col1, col2, col3 = st.columns(3)
with col1:
    search = st.text_input("Поиск по названию", placeholder="Например: Сканер")
with col2:
    min_price = st.number_input("Мин. цена", min_value=0.0, value=0.0, step=100.0)
with col3:
    max_price = st.number_input("Макс. цена (0 = без лимита)", min_value=0.0, value=0.0, step=100.0)

params = {}
if search.strip():
    params["search"] = search.strip()
if min_price > 0:
    params["min_price"] = min_price
if max_price > 0:
    params["max_price"] = max_price

# --- Таблица товаров ---
st.subheader("Список товаров")
try:
    resp = requests.get(f"{API_URL}/items", params=params, timeout=5)
    resp.raise_for_status()
    items = resp.json()
    if items:
        st.dataframe(items, use_container_width=True)
    else:
        st.info("Товаров по заданным условиям не найдено.")
except requests.RequestException as e:
    st.error(f"Не удалось получить товары с API: {e}")
    items = []

st.divider()

# --- Добавление нового товара (POST) ---
st.subheader("Добавить товар")
with st.form("create_item_form", clear_on_submit=True):
    c1, c2 = st.columns(2)
    with c1:
        name = st.text_input("Название*")
        sku = st.text_input("Артикул (SKU)*")
        category_id = st.number_input("ID категории", min_value=0, value=1, step=1)
    with c2:
        price = st.number_input("Цена*", min_value=0.0, value=1000.0, step=50.0)
        quantity = st.number_input("Количество*", min_value=0, value=10, step=1)
        supplier_id = st.number_input("ID поставщика", min_value=0, value=1, step=1)

    submitted = st.form_submit_button("Создать")
    if submitted:
        if not name.strip() or not sku.strip():
            st.warning("Заполни название и артикул.")
        else:
            payload = {
                "name": name.strip(),
                "sku": sku.strip(),
                "price": price,
                "quantity": int(quantity),
                "category_id": int(category_id) if category_id > 0 else None,
                "supplier_id": int(supplier_id) if supplier_id > 0 else None,
            }
            r = requests.post(f"{API_URL}/items/", json=payload, timeout=5)
            if r.status_code in (200, 201):
                st.success("Товар добавлен! Обнови страницу или нажми R.")
                st.rerun()
            else:
                st.error(f"Ошибка ({r.status_code}): {r.text}")

st.divider()

# --- Частичное обновление (PATCH) и удаление (DELETE) ---
col_patch, col_delete = st.columns(2)

with col_patch:
    st.subheader("Изменить товар (PATCH)")
    item_id_patch = st.number_input("ID товара для изменения", min_value=1, value=1, step=1, key="patch_id")
    new_price_str = st.text_input("Новая цена (оставь пустым, если не менять)", placeholder="например: 1500")
    new_qty_str = st.text_input("Новое количество (оставь пустым, если не менять)", placeholder="например: 25")

    if st.button("Обновить товар"):
        patch_data = {}
        if new_price_str.strip():
            patch_data["price"] = float(new_price_str.strip())
        if new_qty_str.strip():
            patch_data["quantity"] = int(new_qty_str.strip())

        if not patch_data:
            st.warning("Укажи хотя бы одно поле для обновления.")
        else:
            r = requests.patch(f"{API_URL}/items/{int(item_id_patch)}", json=patch_data, timeout=5)
            if r.status_code == 200:
                st.success("Товар обновлён!")
                st.rerun()
            else:
                st.error(f"Ошибка ({r.status_code}): {r.text}")

with col_delete:
    st.subheader("Удалить товар (DELETE)")
    item_id_del = st.number_input("ID товара для удаления", min_value=1, value=2, step=1, key="del_id")
    if st.button("Удалить товар", type="primary"):
        r = requests.delete(f"{API_URL}/items/{int(item_id_del)}", timeout=5)
        if r.status_code in (200, 204):
            st.success("Товар удалён!")
            st.rerun()
        else:
            st.error(f"Ошибка ({r.status_code}): {r.text}")